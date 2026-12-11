"""NoteLens: lecture-note image quality analyzer."""

__version__ = "1.0.0"

from .analyzer import AnalysisConfig, ImageAnalysis, analyze_image, decode_image

__all__ = [
    "AnalysisConfig",
    "ImageAnalysis",
    "analyze_image",
    "decode_image",
]
