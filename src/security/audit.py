import json
import logging
from datetime import datetime, timezone

logger = logging.getLogger("commerceops.audit")

if not logger.handlers:
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter("%(message)s"))
    logger.addHandler(handler)

logger.setLevel(logging.INFO)
logger.propagate = False


def audit_event(
    event: str,
    merchant_id: str,
    tool_name: str = "",
    status: str = ""
) -> None:

    record = {
        "timestamp": datetime.now(timezone.utc).isoformat(),
        "event": event,
        "merchant_id": merchant_id,
        "tool_name": tool_name,
        "status": status,
    }

    logger.info(json.dumps(record))
