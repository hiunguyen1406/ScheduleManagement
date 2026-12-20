"""UTL-06. Chỉ gửi thông điệp đã định nghĩa sẵn cho client."""
import logging

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from starlette.exceptions import HTTPException

from app.schemas.error import ErrorCode, ErrorResponse

logger = logging.getLogger(__name__)

ERRORS = {
    400: (ErrorCode.BAD_REQUEST, "Yêu cầu không hợp lệ."),
    401: (ErrorCode.UNAUTHORIZED, "Cần đăng nhập bằng thông tin hợp lệ."),
    403: (ErrorCode.FORBIDDEN_ROLE, "Bạn không có quyền thực hiện thao tác này."),
    404: (ErrorCode.NOT_FOUND, "Không tìm thấy tài nguyên."),
    409: (ErrorCode.CONFLICT, "Dữ liệu xung đột với trạng thái hiện tại."),
    422: (ErrorCode.VALIDATION_ERROR, "Dữ liệu đầu vào không hợp lệ."),
    502: (ErrorCode.GOOGLE_API_ERROR, "Không thể hoàn tất yêu cầu với Google."),
    500: (ErrorCode.INTERNAL_ERROR, "Đã xảy ra lỗi trong quá trình xử lý."),
}


class AppError(Exception):
    def __init__(self, status: int):
        if status not in ERRORS:
            raise ValueError("Mã lỗi ngoài hợp đồng 2.3.2")
        self.status = status
        super().__init__(ERRORS[status][0].value)


def error_responses(*statuses: int) -> dict:
    return {status: {"model": ErrorResponse, "description": ERRORS[status][1]}
            for status in statuses}


def error_json(status: int, headers=None) -> JSONResponse:
    code, message = ERRORS.get(status, ERRORS[400 if status < 500 else 500])
    body = ErrorResponse(code=code, message=message)
    return JSONResponse(body.model_dump(mode="json"), status_code=status, headers=headers)


def register_error_handlers(app: FastAPI) -> None:
    @app.exception_handler(AppError)
    async def on_application_error(request: Request, exc: AppError):
        return error_json(exc.status)

    @app.exception_handler(HTTPException)
    async def on_http_error(request: Request, exc: HTTPException):
        return error_json(exc.status_code, exc.headers)

    @app.exception_handler(RequestValidationError)
    async def on_validation_error(request: Request, exc: RequestValidationError):
        return error_json(422)

    # Bắt lỗi trước khi Uvicorn ghi traceback chứa dữ liệu nhạy cảm.
    @app.middleware("http")
    async def on_unexpected_error(request: Request, call_next):
        try:
            return await call_next(request)
        except Exception as exc:
            logger.error("INTERNAL_ERROR method=%s type=%s", request.method, type(exc).__name__)
            return error_json(500)
