from pydantic import BaseModel


class HealthResponse(BaseModel):
    status: str
    model_loaded: bool


class HairSwapResponse(BaseModel):
    success: bool
    message: str
    output_url: str | None = None


class ErrorResponse(BaseModel):
    success: bool = False
    error: str
    detail: str | None = None
