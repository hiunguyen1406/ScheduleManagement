# Schedule Management

Repo chung của nhóm mình cho bài tập lớn môn Phát triển phần mềm hướng dịch vụ. Bọn mình làm ứng dụng quản lý lịch cá nhân, lịch nhóm và ghi chú công việc, có đồng bộ với Google Calendar.

Hiện tại mình đã dựng xong khung FastAPI và kết nối PostgreSQL. **Lần đầu chạy, mọi người cứ kiểm tra [trang health](http://127.0.0.1:8000/health) trước.** Nếu thấy `{"status":"ok"}` thì server đã lên. [Swagger](http://127.0.0.1:8000/docs) lúc này vẫn ghi `No operations defined in spec!` vì nhóm chưa ghép các API nghiệp vụ.

[Chạy lần đầu](#chạy-lần-đầu-trên-windows) · [Mở lại dự án](#những-lần-sau) · [Chia phần việc](#mỗi-người-bắt-đầu-từ-đâu) · [Gửi code](#gửi-code-lên-github) · [Gỡ lỗi](#nếu-chạy-chưa-được)

## Chạy lần đầu trên Windows

Mọi người cần **Git, Python 3.12 và Docker Desktop**. Ai đã có PostgreSQL thì có thể bỏ qua Docker và làm theo phần bên dưới. Các lệnh ở đây dùng PowerShell, mở trong VS Code cũng được.

### 1. Lấy code về máy

Mở PowerShell ở thư mục muốn lưu bài rồi chạy lần lượt các lệnh dưới đây. Repo công khai nên ai cũng có thể tải code về. Để đẩy nhánh lên repo nhóm, mọi người nhớ nhận lời mời cộng tác trên GitHub.

```powershell
git clone https://github.com/kyzfreal/ScheduleManagement.git
cd ScheduleManagement
python --version
Copy-Item .env.example .env
```

Nếu máy đã có thư mục dự án thì mở thẳng thư mục đó. Chỉ copy `.env.example` khi chưa có `.env` để tránh ghi đè cấu hình đang dùng.

### 2. Chọn một cách chạy PostgreSQL

**Dùng Docker Desktop** là cách mình đã thử trên Windows. Mở Docker Desktop, chờ Docker chạy xong. Mở file `.env` nằm cạnh README này và sửa đúng hai chỗ:

- Điền mật khẩu tự đặt sau `POSTGRES_PASSWORD=`.
- Thay chữ `CHANGE_ME` trong `DATABASE_URL` bằng **chính mật khẩu vừa điền**.

Mỗi máy dùng mật khẩu riêng. Dùng một chuỗi dài gồm chữ và số cho dễ điền vào URL. Để nguyên các dòng còn lại, lưu file rồi chạy ở thư mục `ScheduleManagement`:

```powershell
docker compose up -d --wait db
docker compose ps db
```

Thấy `healthy` ở cột STATUS là sang bước 3 được rồi. Docker chỉ chạy PostgreSQL. Phần Python mình chạy trực tiếp trên máy để sửa code cho tiện.

<details>
<summary>Máy đã có PostgreSQL, mình muốn dùng luôn</summary>

Tạo một database trống tên `schedule_acceptance`, dùng tài khoản có quyền tạo bảng trong database này. Trong `.env`, sửa `DATABASE_URL` cho khớp với tên đăng nhập, mật khẩu và cổng trên máy. Ví dụ nếu PostgreSQL chạy ở cổng 5432:

```dotenv
DATABASE_URL=postgresql+psycopg://ten_dang_nhap:mat_khau@127.0.0.1:5432/schedule_acceptance
```

Nếu mật khẩu có ký tự đặc biệt như `@` hay `#`, nhớ mã hóa chúng trong URL. Bộ test có thử ghi và hoàn tác dữ liệu, nên dùng database riêng có đuôi `_acceptance`. Bỏ qua các lệnh `docker compose` trong hướng dẫn này.

</details>

### 3. Cài thư viện và kiểm tra kết nối

Từ thư mục `ScheduleManagement`, chạy lần lượt các lệnh dưới đây. Nếu lệnh nào báo lỗi thì dừng ở đó để xem nguyên nhân, đừng chạy tiếp cả đoạn.

```powershell
cd backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

Khi thấy `(.venv)` ở đầu dòng là có thể cài thư viện. Nếu chưa chắc, chạy `python -c "import sys; print(sys.executable)"` và kiểm tra đường dẫn có kết thúc bằng `backend\.venv\Scripts\python.exe` không. Nếu PowerShell báo chặn script, xem [cách chạy dự phòng](#nếu-chạy-chưa-được) trước khi cài.

```powershell
python -m pip install -r requirements.txt
python -m pip check
python -m alembic upgrade head
python -m pytest tests/foundation -q
```

Ở bản khung 4.1, máy mình chạy được **29 passed**. Nếu Alembic chạy xong mà chưa thấy bảng lịch hay người dùng thì vẫn đúng ở bước này. Thanh Hiếu sẽ bổ sung các bảng ở phần 4.2.

### 4. Bật API

Vẫn ở cửa sổ PowerShell vừa chạy test, gõ:

```powershell
python -m uvicorn app.main:app --reload --no-access-log
```

Giữ cửa sổ này mở trong lúc làm bài. Vào [health](http://127.0.0.1:8000/health) để kiểm tra server, [Swagger](http://127.0.0.1:8000/docs) để thử API khi đã ghép, hoặc [openapi.json](http://127.0.0.1:8000/openapi.json) để xem cấu trúc dữ liệu. Nếu chỉ mở `http://127.0.0.1:8000/` thì sẽ thấy 404 vì nhóm chưa tạo trang chủ.

## Những lần sau

Mở PowerShell ở thư mục có file `compose.yaml`. Mỗi lần mở terminal mới, chỉ cần kích hoạt lại môi trường đã tạo. Nếu dùng PostgreSQL cài sẵn thì bỏ qua lệnh Docker.

```powershell
docker compose up -d --wait db
cd backend
.\.venv\Scripts\Activate.ps1
python -m uvicorn app.main:app --reload --no-access-log
```

Nếu vừa kéo code mới có thay đổi `requirements.txt` hoặc thư mục `migrations/versions`, chạy hai lệnh sau trong `backend` trước khi bật API:

```powershell
python -m pip install -r requirements.txt
python -m alembic upgrade head
```

Làm xong bấm **Ctrl+C** để tắt API, rồi gõ `deactivate` để thoát môi trường ảo. Nếu dùng Docker, quay lại thư mục gốc bằng `cd ..` rồi chạy `docker compose stop db`. Dữ liệu vẫn còn cho lần sau.

## Mỗi người bắt đầu từ đâu?

| Phần | Chỗ cần xem trước |
|---|---|
| Khánh · 4.1 và 4.5 | [Router chung](backend/app/api/v1/router.py) và [các tầng dịch vụ](backend/app/services). Mình phụ trách khung, nhóm, lịch nhóm và phân quyền. |
| Thanh Hiếu · 4.2 | Dùng lại `Base` trong [database.py](backend/app/core/database.py). Viết model ở [models](backend/app/models), DTO ở [schemas](backend/app/schemas). Nhớ import model trong [models/__init__.py](backend/app/models/__init__.py) để Alembic nhận ra bảng mới. |
| Duy · 4.3 và 4.4 | Ghép JWT vào [get_current_user](backend/app/core/dependencies.py). Hiện hàm này trả 401 cho đến khi có xác thực thật. Phần sự kiện và ghi chú cá nhân dùng chung đường dẫn với lịch nhóm, hai đứa mình thống nhất trước khi thêm router nhé. |
| Bá Hiếu · 4.6 | Đặt phần kết nối Google Calendar ở [utility](backend/app/services/utility). Để ý quy ước ngày kết thúc và lúc gửi lịch giới hạn ở dưới. |
| Huế · 4.7 | Mở [Swagger](http://127.0.0.1:8000/docs) để xem API đã ghép. Frontend đang được phép gọi từ `http://localhost:5173`. Nếu dùng cổng khác, thêm địa chỉ vào `CORS_ORIGINS` trong `.env` rồi khởi động lại API. |

### Vài chỗ cần thống nhất để ghép code

- **Thêm API** — [main.py](backend/app/main.py) đã gắn `/api/v1`. Ví dụ muốn có `/api/v1/groups` thì chỉ khai báo `/groups` rồi đăng ký router ở [api/v1/router.py](backend/app/api/v1/router.py). Xem [ví dụ khai báo Swagger](backend/tests/foundation/test_http.py) cho Bearer, `x-task-service`, `x-use-case`, `x-erd-column` và lỗi 422. Router `_test` chỉ dùng khi chạy test.
- **Trả lỗi** — Dùng `raise AppError(403)` và `responses=error_responses(401, 403, 404, 422)` như trong [errors.py](backend/app/services/utility/errors.py). Như vậy frontend luôn nhận hai trường `code` và `message`.
- **Đọc và ghi dữ liệu** — Router viết bằng `def`, lấy Session qua `Depends(get_db)`. Mỗi Entity làm việc với một bảng và chỉ `flush()` khi cần. Task điều phối, `commit()` hoặc `rollback()`. Gọi Google sau khi kết thúc giao dịch SQL. Xem [ví dụ rollback](backend/tests/foundation/test_database.py).
- **Đặt tên** — Tên bảng và cột giữ đúng ERD, còn Python và JSON theo mục 2.3.2. Ví dụ `"Groups"."MaTruongNhom"` tương ứng `leader_id`.
- **Lịch cả ngày** — App tính cả ngày cuối. Nếu chỉ họp ngày 21/12 thì app lưu 21/12 đến 21/12. Khi gửi sang Google, adapter đổi ngày kết thúc thành 22/12. Khi đọc về thì trừ lại một ngày.
- **Lịch chỉ định** — POST tạo sự kiện `selected` trước, PUT danh sách người xem sau. Chỉ gửi Google khi bước hai thành công. Khi tắt lịch chung, thành viên được chỉ định vẫn xem được sự kiện đó.

<details>
<summary>Lệnh tạo migration cho người đang sửa model</summary>

Chạy trong `backend` sau khi đã đăng ký model. Đọc lại file mới trong `migrations/versions` trước khi nâng cấp database. Ai chỉ kéo code về chạy thì dùng `upgrade head` là đủ.

```powershell
.\.venv\Scripts\Activate.ps1
python -m alembic revision --autogenerate -m "create scheduling tables"
python -m alembic upgrade head
python -m alembic current
python -m alembic heads
python -m alembic check
```

</details>

## Gửi code lên GitHub

Mỗi người làm trên một nhánh riêng để lúc ghép dễ xem phần nào thay đổi. Ví dụ khi bắt đầu phần nhóm, mình chạy từ thư mục gốc lúc đã lưu hết việc đang làm:

```powershell
git switch main
git pull --ff-only
git switch -c khanh/lich-nhom
```

Mọi người thay `khanh/lich-nhom` bằng tên nhánh của mình. Chỉ dùng `-c` khi tạo nhánh lần đầu. Trước khi đẩy code, chạy lại test trong `backend` và kiểm tra những file sắp gửi.

```powershell
cd backend
.\.venv\Scripts\Activate.ps1
python -m pytest tests/foundation -q
cd ..
git status --short
git add -p
git diff --cached
git commit -m "Thêm phần xem lịch nhóm"
git push -u origin HEAD
```

`git add -p` cho phép chọn từng đoạn đã sửa. Với file mới, dùng thêm `git add đường-dẫn-file`. Đổi lời nhắn commit cho đúng phần vừa làm, rồi lên GitHub mở **Pull request** vào `main`. Nhớ ghi ngắn gọn đã sửa gì và cách chạy thử để người xem đỡ phải đoán.

**Đừng đẩy `.env`, mật khẩu, token hay file khóa Google lên GitHub.** Nếu cần thêm biến cấu hình, ghi tên biến và giá trị mẫu vào `.env.example`.

## Nếu chạy chưa được

**Nếu PowerShell báo `running scripts is disabled`**, cứ ở trong thư mục `backend` và thay `python` ở đầu mỗi lệnh bằng `.\.venv\Scripts\python.exe`. Ví dụ, để cài thư viện, chạy `.\.venv\Scripts\python.exe -m pip install -r requirements.txt`. Cách này vẫn dùng đúng môi trường của dự án và không cần đổi chính sách chạy script trên máy.

| Lỗi gặp phải | Thử kiểm tra |
|---|---|
| Tải code được nhưng khi push lại báo lỗi 403 | Kiểm tra xem Git đang dùng đúng tài khoản đã nhận lời mời cộng tác chưa. |
| Đã cài thư viện nhưng vẫn báo `ModuleNotFoundError` | Kiểm tra terminal hiện tại đã kích hoạt `.venv` chưa. Trong `backend`, chạy `.\.venv\Scripts\Activate.ps1` rồi thử lại. |
| Docker báo cổng 55432 đã được dùng | Đổi cả `POSTGRES_PORT` và cổng trong `DATABASE_URL` sang cùng một số, rồi chạy lại Compose. |
| PostgreSQL báo sai mật khẩu | Kiểm tra hai chỗ điền mật khẩu trong `.env`. Nếu đã tạo DB từ trước, đổi file `.env` không tự đổi mật khẩu trong DB. Đừng xóa volume nếu còn cần dữ liệu. |
| Swagger trắng nhưng health vẫn chạy | Kiểm tra mạng vì Swagger tải giao diện từ CDN. Thử mở `/openapi.json` để kiểm tra riêng API. |
| Test báo cảnh báo HTTPX | Với phiên bản hiện tại, Starlette có một cảnh báo về TestClient. Xem dòng tổng kết cuối để phân biệt cảnh báo với test bị lỗi. |

Nếu vẫn vướng, gửi lên nhóm **lệnh vừa chạy, thư mục đang đứng và vài dòng lỗi cuối**. Nhớ che mật khẩu hoặc token trước khi chụp màn hình.
