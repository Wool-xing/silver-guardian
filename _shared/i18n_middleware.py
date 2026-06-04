"""FastAPI middleware that sets locale from Accept-Language header."""
from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware
from _shared.i18n import set_locale

SUPPORTED = {"zh-CN", "zh", "en"}


class LocaleMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next):
        header = request.headers.get("Accept-Language", "en")
        # Parse Accept-Language: "zh-CN,zh;q=0.9,en;q=0.8"
        locale = "en"
        best_q = 0.0
        for part in header.split(","):
            seg = part.strip().split(";")
            lang = seg[0].strip()
            q = 1.0
            if len(seg) > 1 and seg[1].strip().startswith("q="):
                try:
                    q = float(seg[1].strip()[2:])
                except ValueError:
                    pass
            if lang in SUPPORTED and q > best_q:
                locale = lang
                best_q = q
            # Also match prefix (e.g., "zh" matches "zh-CN")
            if lang == "zh" and "zh-CN" in SUPPORTED and q > best_q:
                locale = "zh-CN"
                best_q = q
        if locale == "zh":
            locale = "zh-CN"
        set_locale(locale)
        return await call_next(request)
