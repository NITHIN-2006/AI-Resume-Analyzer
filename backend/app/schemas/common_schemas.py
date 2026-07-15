from datetime import datetime, timezone
from typing import Any, Optional
from pydantic import BaseModel, Field


class APIResponse(BaseModel):
    success: bool
    message: str
    data: Optional[Any] = None
    errors: Optional[Any] = None
    timestamp: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))