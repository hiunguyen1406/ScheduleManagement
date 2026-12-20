# Schedule Management · Khung Web API 4.1

Backend FastAPI cho bài tập lớn SOA quản lý lịch cá nhân, lịch nhóm và ghi chú. Giai đoạn A cung cấp hạ tầng và mẫu hợp đồng. Các nghiệp vụ thuộc 4.2–4.6 sẽ được ghép sau. Swagger ở đợt này hiển thị tên ứng dụng và danh sách thao tác rỗng. Route thử chỉ được gắn vào app riêng của pytest.

## 1. Chạy trên Windows

Dùng Python 3.12, Git, PowerShell và PostgreSQL. Có thể dùng Docker Compose với một container PostgreSQL 16. Mở PowerShell tại thư mục chứa README này.

```powershell
git status --short
python --version
if (-not (Test-Path .env)) { Copy-Item .env.example .env }
git check-ignore .env
```

Mở `.env`, đặt POSTGRES_PASSWORD riêng rồi thay CHANGE_ME trong DATABASE_URL bằng cùng mật khẩu. Có thể tạo mật khẩu dạng hex để tránh ký tự đặc biệt trong URL. Chỉ lưu thông tin thật trong .env cục bộ. Biến môi trường được hệ điều hành cấp có độ ưu tiên cao hơn file. Cấu hình mẫu dùng DB riêng `schedule_acceptance` tại 127.0.0.1:55432, API_PREFIX=/api/v1 và origin dev http://localhost:5173.

**Cách A · Docker Compose.** Khởi động Docker Desktop, chạy tại gốc repo. Chờ db báo healthy.

```powershell
docker compose config --quiet
docker compose up -d --wait db
docker compose ps db
```

**Cách B · PostgreSQL sẵn có.** Tạo database thử riêng với tên có đuôi `_acceptance`. Cấp cho tài khoản phát triển quyền tạo bảng trong DB này. Đặt DATABASE_URL theo dạng `postgresql+psycopg://user:password@127.0.0.1:5432/schedule_acceptance`. Thay các giá trị mẫu và mã hóa ký tự đặc biệt trong URL. Bỏ qua ba lệnh Docker.

**Cài đặt và chạy.** Thực hiện từ gốc repo. Dừng nếu có lệnh lỗi. Dùng thẳng Python trong venv để tránh thay đổi ExecutionPolicy.

```powershell
Set-Location backend
python -m venv .venv
$py = (Resolve-Path .\.venv\Scripts\python.exe).Path
& $py -m pip install -r requirements.txt
& $py -m pip check
& $py -m alembic heads
& $py -m alembic upgrade head
& $py -m alembic current
& $py -m alembic upgrade head
& $py -m alembic check
& $py -m pytest tests/foundation -q -ra
& $py -m uvicorn app.main:app --host 127.0.0.1 --port 8000 --no-access-log
```

Giữ `--no-access-log` khi chạy để Uvicorn không ghi URL chứa tham số vào log. UTL-06 vẫn ghi loại lỗi hệ thống và phương thức HTTP.

Giai đoạn A chưa có revision nghiệp vụ. Khi đó heads và current để trống, upgrade head chạy được hai lần, check báo không có thay đổi. Nếu đã ghép model, kiểm tra thêm bảng và revision thật. Các bài thử ghi dùng bảng tạm theo tên ngẫu nhiên, tự dọn khi xong, chỉ chạy trên DB riêng có đuôi _acceptance. Bộ test HTTP giả định origin và prefix theo mẫu. Giữ nguyên chúng khi nghiệm thu.

Mở [Swagger UI](http://127.0.0.1:8000/docs) trên trình duyệt. Swagger cần truy cập CDN của giao diện. Trong PowerShell thứ hai, kiểm tra thêm các URL sau.

```powershell
Invoke-RestMethod http://127.0.0.1:8000/health
Invoke-RestMethod http://127.0.0.1:8000/openapi.json
curl.exe -i http://127.0.0.1:8000/api/v1/_test/groups/10
```

Mong đợi health trả 200 và `{"status":"ok"}`, OpenAPI 3.1.x không liệt kê health. URL _test trên server thật trả 404 NOT_FOUND. Health chỉ xác nhận tiến trình. Chạy test_database.py để xác nhận SQL. Dừng server bằng Ctrl+C. Tại gốc repo, `docker compose stop db` dừng DB riêng và giữ dữ liệu.

## 2. Bản đồ tích hợp

Đường dẫn dưới đây tính từ backend. Dùng một ứng dụng với router HTTP, ba tầng dịch vụ và một PostgreSQL. Giao diện công khai mô tả bằng OpenAPI 3.1 và JSON Schema.

| Phụ trách | Điểm ghép | Cách dùng |
|---|---|---|
| Khánh 4.1 | app/main.py, app/core/config.py, app/api/v1/router.py | create_app() và settings. Đăng ký router bằng router.include_router(...), prefix /api/v1 chỉ được thêm ở main.py. |
| Khánh 4.1 | app/services/utility/errors.py, app/schemas/error.py | UTL-06 xử lý AppError và lỗi framework. Ví dụ raise AppError(403). Dùng responses=error_responses(401, 403, 404, 422) để xuất đúng ErrorResponse. |
| Thanh Hiếu 4.2 | app/core/database.py, app/models, app/schemas, migrations | Dùng chung Base, engine và get_db. Import model vào app/models/__init__.py trước khi sinh revision. Quản lý DTO nghiệp vụ ở schemas, dùng lại ErrorResponse. |
| Duy 4.3–4.4 | app/core/dependencies.py, app/api/v1 | get_current_user trả CurrentUser(user_id) sau xác minh JWT. Hiện tại luôn từ chối với 401. Chỉ thay dependency trong test. Duy và Khánh dùng chung router events, notes cho các nhánh cá nhân và nhóm. |
| Khánh 4.5 | app/services/task, app/services/entity | GET nhóm dùng TSK-07 điều phối ENT-02 đọc Groups, ENT-03 đọc GroupMembers. Từng Entity đọc ghi đúng bảng của mình, không gọi chéo. |
| Bá Hiếu 4.6 | app/services/utility | Đặt adapter Google ở UTL-03, thực hiện yêu cầu mạng sau khi kết thúc giao dịch SQL. |
| Huế 4.7 | /docs, /openapi.json, CORS_ORIGINS | Đối chiếu giao diện và tài liệu sinh ra. Người viết mỗi router khai báo schema, mã trả về, operation_id, tags và metadata truy vết. |

**Khi ghép model.** Thanh Hiếu chạy từ backend với venv ở trên. Chỉ tạo revision khi có thay đổi thực và kiểm tra file sinh ra trước khi nâng cấp DB thử.

```powershell
& $py -m alembic revision --autogenerate -m "create scheduling tables"
& $py -m alembic upgrade head
& $py -m alembic check
```

**Quy ước cho các module**

- Router dùng def. SQLAlchemy đồng bộ với psycopg[binary]. Dùng Depends(get_db) cho cùng Session trong request. Entity chỉ flush khi cần. Task commit hoặc rollback, dependency đóng Session. Xem tests/foundation/test_database.py.
- DB giữ tên đúng ERD, ví dụ "Groups"."MaTruongNhom" ánh xạ leader_id. Python và JSON dùng snake_case tiếng Anh. Không để Entity phụ thuộc router.
- Xem mẫu thao tác ở tests/foundation/test_http.py cho Bearer, x-task-service, x-use-case và x-erd-column. Giữ schema lỗi 422. Mọi lỗi hợp đồng trả code và message. Không import router thử từ app.
- Sự kiện cả ngày tính cả ngày cuối. Adapter cộng một ngày khi gửi Google, trừ một ngày khi nhận. Sự kiện có giờ giữ end_time > start_time.
- POST tạo selected giữ nội bộ rồi PUT viewers mới được đồng bộ. Tắt lịch chung vẫn cho người được chỉ định còn trong nhóm xem selected.

## 3. Xử lý lỗi thường gặp

| Triệu chứng | Kiểm tra |
|---|---|
| Thiếu DATABASE_URL hoặc driver sai | File .env nằm cạnh README, dùng postgresql+psycopg. Kiểm tra biến môi trường cũ. |
| DB chưa sẵn sàng hoặc trùng cổng | Kiểm tra docker compose ps db. Đổi đồng thời POSTGRES_PORT và cổng của DATABASE_URL rồi chạy lại Compose. |
| Đổi mật khẩu nhưng đăng nhập thất bại | Volume đã khởi tạo giữ thông tin ban đầu. Khớp lại cấu hình với tài khoản đã có, không xóa volume chứa dữ liệu. |
| CORS bị chặn | So sánh đúng giao thức, tên máy và cổng. CORS_ORIGINS cần là mảng JSON. Khởi động lại app sau khi sửa .env. |
| Alembic bỏ sót bảng | Kiểm tra import ở app/models/__init__.py, đúng Base và đúng DB thử. |
| Test HTTP có cảnh báo về HTTPX | Bản Starlette đã ghim còn hỗ trợ TestClient với HTTPX và báo deprecation. Giữ bộ phiên bản đồng nhất khi chạy nghiệm thu. |
