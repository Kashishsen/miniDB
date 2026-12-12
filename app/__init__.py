"""
MiniDB - Application Package
Exports:
- AppController
- Constants & tokens
"""

from app.controller import AppController
from app.constants import (
    APP_NAME,
    APP_SUBTITLE,
    APP_VERSION,
    COLOR_BG_DARK,
    COLOR_SURFACE_DARK,
    COLOR_CARD_DARK,
    COLOR_PRIMARY,
    COLOR_ACCENT,
    COLOR_SUCCESS,
    COLOR_WARNING,
    COLOR_DANGER,
    COLOR_TEXT_PRIMARY,
    COLOR_TEXT_SECONDARY,
)

__all__ = [
    "AppController",
    "APP_NAME",
    "APP_SUBTITLE",
    "APP_VERSION",
    "COLOR_BG_DARK",
    "COLOR_SURFACE_DARK",
    "COLOR_CARD_DARK",
    "COLOR_PRIMARY",
    "COLOR_ACCENT",
    "COLOR_SUCCESS",
    "COLOR_WARNING",
    "COLOR_DANGER",
    "COLOR_TEXT_PRIMARY",
    "COLOR_TEXT_SECONDARY",
]
