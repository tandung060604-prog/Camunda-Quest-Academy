"""Generate deterministic quality variants from the synthetic OCR base image."""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any, Callable

from PIL import Image, ImageDraw, ImageEnhance, ImageFilter


ROOT = Path(__file__).resolve().parent
IMAGES_DIR = ROOT / "images"
LABELS_DIR = ROOT / "labels"
BASE_SAMPLE_ID = "identity-test-001"
BASE_IMAGE = IMAGES_DIR / f"{BASE_SAMPLE_ID}.png"
BASE_LABEL = LABELS_DIR / f"{BASE_SAMPLE_ID}.json"


def file_sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as file:
        for chunk in iter(lambda: file.read(64 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest().upper()


def rotate_plus_3(image: Image.Image) -> Image.Image:
    return image.rotate(
        3,
        resample=Image.Resampling.BICUBIC,
        expand=True,
        fillcolor="#FFFFFF",
    )


def darken(image: Image.Image) -> Image.Image:
    return ImageEnhance.Brightness(image).enhance(0.55)


def gaussian_blur(image: Image.Image) -> Image.Image:
    return image.filter(ImageFilter.GaussianBlur(radius=2.5))


def occlude_date_of_birth(image: Image.Image) -> Image.Image:
    draw = ImageDraw.Draw(image)
    draw.rectangle((1080, 610, 1250, 690), fill="#D8D8D8")
    return image


VariantTransform = Callable[[Image.Image], Image.Image]

VARIANTS: tuple[dict[str, Any], ...] = (
    {
        "sampleId": "identity-test-003",
        "fileName": "identity-test-003-rotate-plus-3.png",
        "qualityVariant": "rotate_plus_3_degrees",
        "transform": {
            "rotationDegrees": 3,
            "expand": True,
            "fillColor": "#FFFFFF",
            "resampling": "bicubic",
        },
        "expectedOutcome": "AUTO_CONTINUE",
        "apply": rotate_plus_3,
    },
    {
        "sampleId": "identity-test-005",
        "fileName": "identity-test-005-dark.png",
        "qualityVariant": "dark_brightness_0_55",
        "transform": {"brightnessFactor": 0.55},
        "expectedOutcome": "MANUAL_REVIEW",
        "apply": darken,
    },
    {
        "sampleId": "identity-test-007",
        "fileName": "identity-test-007-gaussian-blur.png",
        "qualityVariant": "gaussian_blur_radius_2_5",
        "transform": {"gaussianBlurRadius": 2.5},
        "expectedOutcome": "MANUAL_REVIEW",
        "apply": gaussian_blur,
    },
    {
        "sampleId": "identity-test-009",
        "fileName": "identity-test-009-occluded-dob.png",
        "qualityVariant": "partial_date_of_birth_occlusion",
        "transform": {
            "occlusionRectangle": [1080, 610, 1250, 690],
            "fillColor": "#D8D8D8",
        },
        "expectedOutcome": "MANUAL_REVIEW",
        "apply": occlude_date_of_birth,
    },
)


def main() -> None:
    if not BASE_IMAGE.is_file() or not BASE_LABEL.is_file():
        raise FileNotFoundError("Synthetic base image and label must exist before generation.")

    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    LABELS_DIR.mkdir(parents=True, exist_ok=True)

    base_label = json.loads(BASE_LABEL.read_text(encoding="utf-8"))
    expected_fields = base_label["expectedFields"]
    warning = base_label["warning"]
    manifest_samples = [
        {
            "sampleId": BASE_SAMPLE_ID,
            "image": f"images/{BASE_SAMPLE_ID}.png",
            "label": f"labels/{BASE_SAMPLE_ID}.json",
            "qualityVariant": base_label["qualityVariant"],
            "expectedOutcome": base_label["expectedOutcome"],
        }
    ]

    with Image.open(BASE_IMAGE) as source:
        base_image = source.convert("RGB")

    for variant in VARIANTS:
        transformed = variant["apply"](base_image.copy())
        image_path = IMAGES_DIR / variant["fileName"]
        transformed.save(image_path, format="PNG", optimize=True)

        label_path = LABELS_DIR / f"{variant['sampleId']}.json"
        label = {
            "sampleId": variant["sampleId"],
            "image": f"../images/{variant['fileName']}",
            "sourceSampleId": BASE_SAMPLE_ID,
            "synthetic": True,
            "officialDocument": False,
            "warning": warning,
            "qualityVariant": variant["qualityVariant"],
            "transform": variant["transform"],
            "expectedFields": expected_fields,
            "expectedOutcome": variant["expectedOutcome"],
            "imageMetadata": {
                "width": transformed.width,
                "height": transformed.height,
                "sha256": file_sha256(image_path),
            },
        }
        label_path.write_text(
            json.dumps(label, ensure_ascii=False, indent=2) + "\n",
            encoding="utf-8",
        )
        manifest_samples.append(
            {
                "sampleId": variant["sampleId"],
                "image": f"images/{variant['fileName']}",
                "label": f"labels/{variant['sampleId']}.json",
                "qualityVariant": variant["qualityVariant"],
                "expectedOutcome": variant["expectedOutcome"],
            }
        )
        print(f"{variant['sampleId']}: {image_path.name} [{file_sha256(image_path)}]")

    manifest = {
        "dataset": "synthetic-identity-ocr-demo",
        "synthetic": True,
        "officialDocument": False,
        "warning": warning,
        "source": "Image-generated fictional base plus deterministic Pillow transforms",
        "samples": manifest_samples,
    }
    (ROOT / "manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )


if __name__ == "__main__":
    main()
