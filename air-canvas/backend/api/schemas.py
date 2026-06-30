"""
Pydantic Request/Response Schemas

Validates all API input and provides structured responses.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class SaveRequest(BaseModel):
    filename: Optional[str] = Field(
        None, description="Desired filename (without extension)"
    )
    data: str = Field(
        ..., description="Base64-encoded PNG data URL"
    )


class SaveResponse(BaseModel):
    url: str
    filename: str


class CaptureInfo(BaseModel):
    filename: str
    url: str
    size_bytes: int
    modified: str


class ListCapturesResponse(BaseModel):
    captures: List[CaptureInfo]


class HealthResponse(BaseModel):
    status: str
    version: str
    camera: bool
    processor: bool
    clients: int


class AiRecognitionRequest(BaseModel):
    """Shape / handwriting recognition input."""
    data: str = Field(
        ..., description="Base64-encoded PNG of the drawn canvas"
    )


class AiRecognitionResponse(BaseModel):
    shapes: List[dict] = Field(
        default_factory=list,
        description="Recognised shapes with type and confidence",
    )
    text: str = Field(
        "", description="Predicted text (handwriting recognition)"
    )
