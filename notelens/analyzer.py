"""Core image-quality analysis functions used by the NoteLens app and CLI.

The metrics are transparent image-processing heuristics, not an AI model and
not a guarantee that text in an image is readable.
"""

from __future__ import annotations

from dataclasses import asdict, dataclass
from pathlib import Path
from typing import Any

import cv2
import numpy as np


@dataclass(frozen=True)
class AnalysisConfig:
    """Thresholds used to flag potentially hard-to-read note photos."""

    min_sharpness: float = 80.0
    min_brightness: float = 75.0
    max_brightness: float = 220.0
    min_contrast: float = 30.0
    min_width: int = 1000
    min_height: int = 700

    def validate(self) -> None:
        if self.min_sharpness < 0:
            raise ValueError("min_sharpness must be >= 0")
        if not 0 <= self.min_brightness < self.max_brightness <= 255:
            raise ValueError("brightness thresholds must satisfy 0 <= min < max <= 255")
        if self.min_contrast < 0:
            raise ValueError("min_contrast must be >= 0")
        if self.min_width < 1 or self.min_height < 1:
            raise ValueError("minimum image dimensions must be positive")


@dataclass(frozen=True)
class ImageAnalysis:
    """Measured image properties, component scores, and quality assessment."""

    filename: str
    width: int
    height: int
    brightness: float
    contrast: float
    sharpness: float
    sharpness_score: float
    brightness_score: float
    contrast_score: float
    resolution_score: float
    score: float
    status: str
    issues: tuple[str, ...]
    recommendations: tuple[str, ...]

    def to_dict(self) -> dict[str, Any]:
        result = asdict(self)
        result["issues"] = "; ".join(self.issues) if self.issues else "없음"
        result["recommendations"] = (
            " / ".join(self.recommendations)
            if self.recommendations
            else "현재 기준에서 뚜렷한 개선 항목이 없습니다."
        )
        return result


def decode_image(image_bytes: bytes, filename: str = "uploaded_image") -> np.ndarray:
    """Decode image bytes into an OpenCV BGR image.

    Raises:
        ValueError: when the uploaded bytes are empty or are not a supported image.
    """
    if not image_bytes:
        raise ValueError("이미지 파일이 비어 있습니다.")

    encoded = np.frombuffer(image_bytes, dtype=np.uint8)
    image = cv2.imdecode(encoded, cv2.IMREAD_COLOR)
    if image is None:
        suffix = Path(filename).suffix.lower()
        raise ValueError(
            "이미지를 읽을 수 없습니다. JPG 또는 PNG 파일인지 확인하세요. "
            f"(확장자: {suffix or '없음'})"
        )
    return image


def analyze_image(
    image: np.ndarray,
    filename: str = "image",
    config: AnalysisConfig | None = None,
) -> ImageAnalysis:
    """Measure image metrics and return practical photo-taking suggestions.

    Sharpness is measured with the variance of the Laplacian. Brightness is the
    mean grayscale value, and contrast is the grayscale standard deviation.
    The total score is a weighted indicator, not a learned probability.
    """
    cfg = config or AnalysisConfig()
    cfg.validate()

    if not isinstance(image, np.ndarray) or image.size == 0:
        raise ValueError("유효한 이미지 배열이 아닙니다.")
    if image.ndim == 2:
        gray = image
    elif image.ndim == 3 and image.shape[2] in (3, 4):
        if image.shape[2] == 4:
            image = cv2.cvtColor(image, cv2.COLOR_BGRA2BGR)
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
    else:
        raise ValueError("이미지는 grayscale, BGR 또는 BGRA 형식이어야 합니다.")

    height, width = gray.shape[:2]
    brightness = float(np.mean(gray))
    contrast = float(np.std(gray))
    sharpness = float(cv2.Laplacian(gray, cv2.CV_64F).var())

    issues: list[str] = []
    recommendations: list[str] = []

    if sharpness < cfg.min_sharpness:
        issues.append("흐림")
        recommendations.append("카메라를 고정하고 초점을 맞춘 뒤 다시 촬영하세요.")
    if brightness < cfg.min_brightness:
        issues.append("너무 어두움")
        recommendations.append("조명을 밝히거나 그림자가 생기지 않는 위치에서 촬영하세요.")
    elif brightness > cfg.max_brightness:
        issues.append("너무 밝음")
        recommendations.append("빛 반사를 피하고 노출을 낮춰 다시 촬영하세요.")
    if contrast < cfg.min_contrast:
        issues.append("대비 부족")
        recommendations.append("종이와 글씨의 명암 차이가 커지도록 조명과 촬영 각도를 조정하세요.")
    if width < cfg.min_width or height < cfg.min_height:
        issues.append("해상도 낮음")
        recommendations.append(f"가능하면 {cfg.min_width}×{cfg.min_height} 픽셀 이상으로 촬영하세요.")

    # Each component is normalized to 0–100. The total retains the original
    # weights so existing project behavior remains consistent.
    sharpness_score = min(100.0, (sharpness / max(cfg.min_sharpness * 3.0, 1.0)) * 100.0)
    brightness_score = 100.0 if cfg.min_brightness <= brightness <= cfg.max_brightness else max(
        0.0,
        100.0 - min(
            abs(brightness - min(max(brightness, cfg.min_brightness), cfg.max_brightness)) * 2.0,
            100.0,
        ),
    )
    contrast_score = min(100.0, (contrast / max(cfg.min_contrast * 2.0, 1.0)) * 100.0)
    resolution_ratio = min(width / cfg.min_width, height / cfg.min_height)
    resolution_score = min(100.0, resolution_ratio * 100.0)

    score = round(
        0.45 * sharpness_score
        + 0.20 * brightness_score
        + 0.20 * contrast_score
        + 0.15 * resolution_score,
        1,
    )
    status = "양호" if not issues else "확인 필요"

    return ImageAnalysis(
        filename=Path(filename).name,
        width=int(width),
        height=int(height),
        brightness=round(brightness, 1),
        contrast=round(contrast, 1),
        sharpness=round(sharpness, 1),
        sharpness_score=round(sharpness_score, 1),
        brightness_score=round(brightness_score, 1),
        contrast_score=round(contrast_score, 1),
        resolution_score=round(resolution_score, 1),
        score=score,
        status=status,
        issues=tuple(issues),
        recommendations=tuple(recommendations),
    )
