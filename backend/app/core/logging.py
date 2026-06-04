import logging
import sys

LOG_FORMAT = "%(asctime)s %(levelname)s [%(name)s] rid=%(request_id)s %(message)s"
DATE_FORMAT = "%Y-%m-%dT%H:%M:%S"


class RequestIDFilter(logging.Filter):
    def filter(self, record):
        from app.core.context import get_request_id
        record.request_id = get_request_id()
        return True


def setup_logging(level: str = "INFO") -> None:
    handler = logging.StreamHandler(sys.stdout)
    handler.setFormatter(logging.Formatter(LOG_FORMAT, DATE_FORMAT))
    handler.addFilter(RequestIDFilter())
    root = logging.getLogger()
    root.handlers.clear()
    root.addHandler(handler)
    root.setLevel(getattr(logging, level.upper(), logging.INFO))
    logging.getLogger("sqlalchemy.engine").setLevel(logging.WARNING)
    logging.getLogger("uvicorn.access").handlers.clear()
    logging.getLogger("uvicorn.access").addHandler(handler)
