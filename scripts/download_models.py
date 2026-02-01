#!/usr/bin/env python3
"""Download HairFastGAN code and pretrained models for local development.

Usage:
    python scripts/download_models.py [--target-dir ./HairFastGAN]
"""

import argparse
import subprocess
import sys
from pathlib import Path


def run(cmd: list[str], **kwargs):
    print(f"$ {' '.join(cmd)}")
    subprocess.run(cmd, check=True, **kwargs)


def main():
    parser = argparse.ArgumentParser(description="Download HairFastGAN + pretrained models")
    parser.add_argument(
        "--target-dir",
        type=Path,
        default=Path("HairFastGAN"),
        help="Directory to clone HairFastGAN into (default: ./HairFastGAN)",
    )
    args = parser.parse_args()
    target = args.target_dir.resolve()

    # Step 1: Clone HairFastGAN if not present
    if not (target / "hair_swap.py").exists():
        print(f"\n==> Cloning HairFastGAN into {target}")
        run(["git", "clone", "https://github.com/AIRI-Institute/HairFastGAN.git", str(target)])
    else:
        print(f"\n==> HairFastGAN already present at {target}")

    # Step 2: Download pretrained models
    pretrained = target / "pretrained_models"
    if pretrained.exists() and any(pretrained.iterdir()):
        print(f"\n==> Pretrained models already present at {pretrained}")
    else:
        print("\n==> Downloading pretrained models from HuggingFace...")
        tmp = Path("/tmp/hf_hairfastgan")
        run(["git", "clone", "https://huggingface.co/AIRI-Institute/HairFastGAN", str(tmp)])
        run(["git", "lfs", "pull"], cwd=str(tmp))

        # Move pretrained_models and input
        if (tmp / "pretrained_models").exists():
            (tmp / "pretrained_models").rename(pretrained)
        if (tmp / "input").exists():
            input_dir = target / "input"
            if not input_dir.exists():
                (tmp / "input").rename(input_dir)

        # Cleanup
        import shutil
        shutil.rmtree(tmp, ignore_errors=True)

    print(f"\n==> Done! Set HAIRFASTGAN_DIR={target} to use with the API.")
    print("    Example:")
    print(f"    HAIRFASTGAN_DIR={target} uvicorn app.main:app --host 0.0.0.0 --port 8000")


if __name__ == "__main__":
    main()
