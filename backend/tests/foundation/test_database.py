"""A04–A06. Chỉ ghi vào bảng thử riêng trong database có đuôi _acceptance."""
from uuid import uuid4

import pytest
from fastapi import Depends, FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import func, select, text
from sqlalchemy.exc import IntegrityError
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from app.core import database as db


def test_postgres():
    assert db.engine.dialect.name == "postgresql"
    assert db.engine.dialect.driver == "psycopg"
    assert not db.engine.dialect.is_async
    with db.engine.connect() as conn:
        value, name = conn.execute(text("SELECT 1, current_database()")).one()
        assert value == 1
        assert name == db.engine.url.database
        print("PostgreSQL", conn.scalar(text("SHOW server_version")), name, "SELECT 1 =", value)


def test_session_per_request(monkeypatch):
    opened, closed, commits = [], [], []

    class ObservedSession(Session):
        def close(self):
            closed.append(self)
            super().close()

        def commit(self):
            commits.append(self)
            super().commit()

    monkeypatch.setattr(db, "SessionLocal", lambda: ObservedSession(db.engine))
    api = FastAPI()

    @api.get("/{fail}")
    def probe(fail: bool, first=Depends(db.get_db), second=Depends(db.get_db)):
        assert first is second
        opened.append(first)
        if fail:
            raise RuntimeError("fixture")
        return True

    with TestClient(api) as client:
        assert client.get("/false").json() is True
        with pytest.raises(RuntimeError, match="fixture"):
            client.get("/true")
    assert len(opened) == 2 and opened[0] is not opened[1]
    assert closed == opened
    assert not commits


class TestSchema(DeclarativeBase):
    __test__ = False


class Probe(TestSchema):
    __tablename__ = "probe_" + uuid4().hex
    key: Mapped[int] = mapped_column(primary_key=True)


def entity_write(session, key):
    session.add(Probe(key=key))
    session.flush()


def task_write(keys):
    with db.SessionLocal() as session:
        try:
            for key in keys:
                entity_write(session, key)
            session.commit()
        except Exception:
            session.rollback()
            raise


def test_transaction():
    assert db.engine.url.database.endswith("_acceptance"), "Chỉ dùng DB riêng *_acceptance"
    assert Probe.__tablename__ not in db.Base.metadata.tables
    Probe.__table__.create(db.engine)
    try:
        with pytest.raises(IntegrityError):
            task_write([1, 1])
        with db.SessionLocal() as after_error:
            assert after_error.scalar(select(func.count()).select_from(Probe)) == 0
        task_write([1, 2])
        with db.SessionLocal() as after_commit:
            assert after_commit.scalars(select(Probe.key).order_by(Probe.key)).all() == [1, 2]
        print("rollback: 0 rows; commit: 2 rows")
    finally:
        Probe.__table__.drop(db.engine)
