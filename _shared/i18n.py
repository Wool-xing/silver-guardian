"""Shared i18n module — JSON-based locale loading with interpolation.

Usage:
    from _shared.i18n import get_text, set_locale
    set_locale("en")
    get_text("auth.invalid_credentials")  # → "Invalid credentials"
    get_text("errors.internal", version="1.0")  # → "Internal server error"
"""
import json
import os
from pathlib import Path
from contextvars import ContextVar
from typing import Any

_current_locale: ContextVar[str] = ContextVar("locale", default="en")
_locales: dict[str, dict[str, str]] = {}

_SHARED_DIR = Path(__file__).parent
_LOCALE_DIR = _SHARED_DIR / "locales"


def _load_locale(locale: str) -> dict[str, str]:
    path = _LOCALE_DIR / f"{locale}.json"
    if not path.exists():
        return {}
    with open(path, encoding="utf-8") as f:
        flat: dict[str, str] = {}
        raw: dict[str, Any] = json.load(f)

        def _flatten(d: dict[str, Any], prefix: str = "") -> None:
            for k, v in d.items():
                key = f"{prefix}.{k}" if prefix else k
                if isinstance(v, dict):
                    _flatten(v, key)
                else:
                    flat[key] = str(v)

        _flatten(raw)
        return flat


def set_locale(locale: str) -> None:
    _current_locale.set(locale)
    if locale not in _locales:
        _locales[locale] = _load_locale(locale)


def get_locale() -> str:
    return _current_locale.get()


def get_text(key: str, **kwargs: Any) -> str:
    locale = get_locale()
    if locale not in _locales:
        _locales[locale] = _load_locale(locale)
    text = _locales.get(locale, {}).get(key)
    if text is None and locale != "en":
        if "en" not in _locales:
            _locales["en"] = _load_locale("en")
        text = _locales.get("en", {}).get(key)
    if text is None:
        return key
    if kwargs:
        return text.format(**kwargs)
    return text


def t(key: str, **kwargs: Any) -> str:
    """Short alias for get_text."""
    return get_text(key, **kwargs)
