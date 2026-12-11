import cv2
import numpy as np
import pytest

from notelens.analyzer import AnalysisConfig, analyze_image, decode_image


def make_test_image(width=1400, height=1000):
    image = np.full((height, width, 3), 245, dtype=np.uint8)
    cv2.putText(image, "LECTURE NOTES", (80, 130), cv2.FONT_HERSHEY_SIMPLEX, 2.0, (20, 20, 20), 5)
    for y in range(240, 850, 90):
        cv2.line(image, (80, y), (width - 100, y), (40, 40, 40), 4)
    return image


def test_analyze_returns_basic_metrics():
    result = analyze_image(make_test_image(), "notes.png")
    assert result.filename == "notes.png"
    assert result.width == 1400
    assert result.height == 1000
    assert 0 <= result.score <= 100
    assert result.status in {"양호", "확인 필요"}


def test_small_image_is_flagged_for_resolution():
    result = analyze_image(make_test_image(320, 240), "small.png")
    assert "해상도 낮음" in result.issues
    assert result.status == "확인 필요"


def test_invalid_bytes_raise_value_error():
    with pytest.raises(ValueError):
        decode_image(b"not an image", "wrong.jpg")


def test_empty_array_raises_value_error():
    with pytest.raises(ValueError):
        analyze_image(np.array([]))


def test_invalid_brightness_config_is_rejected():
    config = AnalysisConfig(min_brightness=230, max_brightness=220)
    with pytest.raises(ValueError):
        analyze_image(make_test_image(), config=config)
