"""Điểm ghép JWT của mục 4.3. Chưa có bộ xác minh thì từ chối mặc định."""
from dataclasses import dataclass
from typing import Annotated

from fastapi import Depends, HTTPException
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

bearer = HTTPBearer(auto_error=False, bearerFormat="JWT")


@dataclass(frozen=True)
class CurrentUser:
    user_id: int


def get_current_user(
    credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)],
) -> CurrentUser:
    # 4.3 sẽ xác minh token và trả CurrentUser. Chỉ test được thay dependency.
    raise HTTPException(status_code=401, headers={"WWW-Authenticate": "Bearer"})
