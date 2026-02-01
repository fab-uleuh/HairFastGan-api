import sys
import uuid
import logging
from pathlib import Path

from app.config import HAIRFASTGAN_DIR, OUTPUT_DIR, DEFAULT_SEED

logger = logging.getLogger(__name__)

# Will be initialized lazily
_hair_fast_instance = None


def _get_hair_fast():
    """Lazily initialize the HairFast model."""
    global _hair_fast_instance

    if _hair_fast_instance is not None:
        return _hair_fast_instance

    # Add HairFastGAN to Python path
    hairfast_path = str(HAIRFASTGAN_DIR)
    if hairfast_path not in sys.path:
        sys.path.insert(0, hairfast_path)

    logger.info("Loading HairFast model...")
    from hair_swap import HairFast, get_parser

    model_args = get_parser().parse_args([])
    _hair_fast_instance = HairFast(model_args)
    logger.info("HairFast model loaded successfully")

    return _hair_fast_instance


def is_model_loaded() -> bool:
    """Check if the model is currently loaded."""
    return _hair_fast_instance is not None


def warmup_model() -> None:
    """Pre-load the model at startup."""
    try:
        _get_hair_fast()
    except Exception as e:
        logger.error(f"Failed to load HairFast model: {e}")


def swap_hair(
    face_path: Path,
    shape_path: Path,
    color_path: Path,
    align: bool = True,
    seed: int = DEFAULT_SEED,
) -> Path:
    """
    Perform hair swap using HairFastGAN.

    Args:
        face_path: Path to the face image
        shape_path: Path to the hair shape reference image
        color_path: Path to the hair color reference image
        align: Whether to align/crop faces
        seed: Random seed for reproducibility

    Returns:
        Path to the output image
    """
    import torch
    from torchvision.utils import save_image

    hair_fast = _get_hair_fast()

    result = hair_fast(
        face_path,
        shape_path,
        color_path,
        align=align,
        seed=seed,
    )

    output_filename = f"{uuid.uuid4().hex}.png"
    output_path = OUTPUT_DIR / output_filename

    # Handle different return types
    if isinstance(result, tuple):
        result_tensor = result[0]
    else:
        result_tensor = result

    if isinstance(result_tensor, torch.Tensor):
        save_image(result_tensor, str(output_path))
    else:
        from PIL import Image
        if isinstance(result_tensor, Image.Image):
            result_tensor.save(str(output_path))
        else:
            raise ValueError(f"Unexpected result type: {type(result_tensor)}")

    logger.info(f"Hair swap result saved to {output_path}")
    return output_path
