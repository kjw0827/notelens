"""Unit tests for NoteLens image-quality analysis."""

from __future__ import annotations

import cv2
import numpy as np
import pytest

from notelens.analyzer import AnalysisConfig, analyze_image, decode_image


def make_test_image(width: int = 1400, height: int = 1000) -> np.ndarray:
    """Create a deterministic synthetic lecture-note image."""
    image = np.full((height, width, 3), 245, dtype=np.uint8)
    cv2.putText(
        image, "LECTURE NOTES", (80, 130), cv2.FONT_HERSHEY_SIMPLEX,
        2.0, (20, 20, 20), 5,
    )
    for y in range(240, min(height - 50, 850), 90):
        cv2.line(image, (80, y), (max(81, width - 100), y), (40, 40, 40), 4)
    return image


def test_analyze_returns_basic_metrics() -> None:
    result = analyze_image(make_test_image(), "notes.png")
    assert result.filename == "notes.png"
    assert result.width == 1400
    assert result.height == 1000
    assert 0 <= result.score <= 100
    assert result.status in {"양호", "확인 필요"}


def test_small_image_is_flagged_for_resolution() -> None:
    result = analyze_image(make_test_image(320, 240), "small.png")
    assert "해상도 낮음" in result.issues
    assert result.status == "확인 필요"


def test_invalid_bytes_raise_value_error() -> None:
    with pytest.raises(ValueError, match="이미지를 읽을 수 없습니다"):
        decode_image(b"not an image", "wrong.jpg")


def test_empty_bytes_raise_value_error() -> None:
    with pytest.raises(ValueError, match="비어 있습니다"):
        decode_image(b"", "empty.png")


def test_valid_png_bytes_are_decoded() -> None:
    image = make_test_image(640, 480)
    success, encoded = cv2.imencode(".png", image)
    assert success
    decoded = decode_image(encoded.tobytes(), "notes.png")
    assert decoded.shape == image.shape
    assert decoded.dtype == np.uint8


def test_empty_array_raises_value_error() -> None:
    with pytest.raises(ValueError, match="유효한 이미지 배열"):
        analyze_image(np.array([]))


def test_grayscale_image_is_supported() -> None:
    gray = cv2.cvtColor(make_test_image(), cv2.COLOR_BGR2GRAY)
    result = analyze_image(gray, "gray.png")
    assert result.width == 1400
    assert result.height == 1000


def test_bgra_image_is_supported() -> None:
    bgra = cv2.cvtColor(make_test_image(), cv2.COLOR_BGR2BGRA)
    result = analyze_image(bgra, "alpha.png")
    assert result.width == 1400
    assert result.height == 1000


def test_invalid_single_channel_3d_array_is_rejected() -> None:
    image = np.zeros((100, 100, 1), dtype=np.uint8)
    with pytest.raises(ValueError, match="grayscale, BGR 또는 BGRA"):
        analyze_image(image)


def test_invalid_brightness_config_is_rejected() -> None:
    config = AnalysisConfig(min_brightness=230, max_brightness=220)
    with pytest.raises(ValueError, match="brightness thresholds"):
        analyze_image(make_test_image(), config=config)


def test_negative_sharpness_threshold_is_rejected() -> None:
    config = AnalysisConfig(min_sharpness=-1)
    with pytest.raises(ValueError, match="min_sharpness"):
        analyze_image(make_test_image(), config=config)


def test_dark_image_is_flagged() -> None:
    dark = np.zeros((1000, 1400, 3), dtype=np.uint8)
    result = analyze_image(dark, "dark.png")
    assert "너무 어두움" in result.issues
    assert result.status == "확인 필요"


def test_overexposed_image_is_flagged() -> None:
    bright = np.full((1000, 1400, 3), 255, dtype=np.uint8)
    result = analyze_image(bright, "bright.png")
    assert "너무 밝음" in result.issues
    assert result.status == "확인 필요"


def test_custom_contrast_threshold_flags_image() -> None:
    config = AnalysisConfig(min_contrast=50)
    result = analyze_image(make_test_image(), "contrast.png", config)
    assert "대비 부족" in result.issues
    assert result.status == "확인 필요"


def test_component_scores_are_exposed_and_bounded() -> None:
    result = analyze_image(make_test_image(), "components.png")
    components = [
        result.sharpness_score,
        result.brightness_score,
        result.contrast_score,
        result.resolution_score,
    ]
    assert all(0 <= value <= 100 for value in components)
    assert result.to_dict()["sharpness_score"] == result.sharpness_score


def test_to_dict_has_readable_issue_and_recommendation_fields() -> None:
    dark = np.zeros((1000, 1400, 3), dtype=np.uint8)
    payload = analyze_image(dark, "dark.png").to_dict()
    assert isinstance(payload["issues"], str)
    assert "너무 어두움" in payload["issues"]
    assert isinstance(payload["recommendations"], str)
    assert payload["recommendations"]

def test_zero_min_width_threshold_is_rejected() -> None:
    config = AnalysisConfig(min_width=0)

    with pytest.raises(ValueError, match="minimum image dimensions"):
        analyze_image(make_test_image(), config=config)