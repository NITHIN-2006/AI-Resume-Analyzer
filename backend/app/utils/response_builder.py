from typing import Any, Optional
from app.schemas.common_schemas import APIResponse


def success_response(message: str, data: Optional[Any] = None) -> APIResponse:
    return APIResponse(success=True, message=message, data=data, errors=None)


def error_response(message: str, errors: Optional[Any] = None) -> APIResponse:
    return APIResponse(success=False, message=message, data=None, errors=errors)