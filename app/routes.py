import uuid
import logging
from pathlib import Path

from fastapi import APIRouter, File, HTTPException, UploadFile
from fastapi.responses import FileResponse

from app.config import ALLOWED_EXTENSIONS, ALIGN_FACES, DEFAULT_SEED, MAX_FILE_SIZE_MB, UPLOAD_DIR
from app.hair_swap_service import is_model_loaded, swap_hair
from app.schemas import ErrorResponse, HealthResponse, HairSwapResponse

logger = logging.getLogger(__name__)
router = APIRouter()


def _validate_image(file: UploadFile, field_name: str) -> None:
    """Validate an uploaded image file."""
    if file.content_type and not file.content_type.startswith("image/"):
        raise HTTPException(
            status_code=400,
            detail=f"{field_name}: must be an image file, got {file.content_type}",
        )

    if file.filename:
        ext = Path(file.filename).suffix.lower()
        if ext not in ALLOWED_EXTENSIONS:
            raise HTTPException(
                status_code=400,
                detail=f"{field_name}: unsupported format '{ext}'. Allowed: {ALLOWED_EXTENSIONS}",
            )


async def _save_upload(file: UploadFile, prefix: str) -> Path:
    """Save an uploaded file and return the path."""
    ext = Path(file.filename or "image.png").suffix.lower() or ".png"
    filename = f"{prefix}_{uuid.uuid4().hex}{ext}"
    filepath = UPLOAD_DIR / filename

    content = await file.read()

    if len(content) > MAX_FILE_SIZE_MB * 1024 * 1024:
        raise HTTPException(
            status_code=400,
            detail=f"File too large (max {MAX_FILE_SIZE_MB}MB)",
        )

    filepath.write_bytes(content)
    return filepath


@router.get("/health", response_model=HealthResponse)
async def health_check():
    """Health check endpoint."""
    return HealthResponse(
        status="healthy",
        model_loaded=is_model_loaded(),
    )


@router.post(
    "/hair-swap",
    response_class=FileResponse,
    responses={
        200: {"content": {"image/png": {}}, "description": "Hair swap result image"},
        400: {"model": ErrorResponse},
        500: {"model": ErrorResponse},
    },
)
async def hair_swap(
    face: UploadFile = File(..., description="Face image - the person whose hair will be changed"),
    shape: UploadFile = File(..., description="Shape reference - hairstyle to transfer"),
    color: UploadFile = File(..., description="Color reference - hair color to transfer"),
):
    """
    Perform hair style transfer.

    Upload three images:
    - **face**: The person whose hair will be modified
    - **shape**: Reference image for the desired hair shape/style
    - **color**: Reference image for the desired hair color

    The shape and color can be the same image if you want both from one reference.

    Returns the resulting image as PNG.
    """
    # Validate uploads
    _validate_image(face, "face")
    _validate_image(shape, "shape")
    _validate_image(color, "color")

    face_path = None
    shape_path = None
    color_path = None

    try:
        # Save uploaded files
        face_path = await _save_upload(face, "face")
        shape_path = await _save_upload(shape, "shape")
        color_path = await _save_upload(color, "color")

        # Perform hair swap
        output_path = swap_hair(
            face_path=face_path,
            shape_path=shape_path,
            color_path=color_path,
            align=ALIGN_FACES,
            seed=DEFAULT_SEED,
        )

        return FileResponse(
            path=str(output_path),
            media_type="image/png",
            filename="hair_swap_result.png",
        )

    except HTTPException:
        raise
    except Exception as e:
        logger.exception("Hair swap failed")
        raise HTTPException(status_code=500, detail=f"Hair swap failed: {str(e)}")
    finally:
        # Clean up uploaded files
        for path in [face_path, shape_path, color_path]:
            if path and path.exists():
                try:
                    path.unlink()
                except OSError:
                    pass
