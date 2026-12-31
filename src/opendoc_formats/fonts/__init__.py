"""Детерминированное разрешение, подмена и аудит шрифтов."""

from opendoc_formats.fonts.cff2_instance import instantiate_cff2
from opendoc_formats.fonts.resolver import (
    FontFace,
    FontResolution,
    FontResolutionReport,
    FontResolver,
    prepare_document_fonts,
)

__all__ = ["FontFace", "FontResolution", "FontResolutionReport", "FontResolver", "instantiate_cff2", "prepare_document_fonts"]
