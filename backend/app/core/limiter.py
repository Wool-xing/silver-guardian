from fastapi import Request
from slowapi import Limiter


def get_remote_address_proxy(request: Request) -> str:
    """Get client IP respecting reverse proxy headers.

    Checks X-Forwarded-For first, then X-Real-IP, then direct client host.
    Ensures rate limiting works correctly behind nginx/Cloudflare/ALB.
    """
    forwarded = request.headers.get("X-Forwarded-For", "")
    if forwarded:
        return forwarded.split(",")[0].strip()
    real_ip = request.headers.get("X-Real-IP", "")
    if real_ip:
        return real_ip.strip()
    return request.client.host if request.client else "unknown"


limiter = Limiter(key_func=get_remote_address_proxy, default_limits=["60/minute"])
