"""Regional fraud detection — delegates to pluggable FraudDetector per jurisdiction.

Each region has its own scam signal definitions in the local language.
Uses LLM for AI reasoning layer on top of rule-based signal extraction.
"""
import sys
import logging
from pathlib import Path

_shared_root = Path(__file__).resolve().parent.parent.parent.parent.parent
if str(_shared_root) not in sys.path:
    sys.path.insert(0, str(_shared_root))
from _shared.regional.fraud import get_fraud_detector

logger = logging.getLogger("silver-guardian")


async def _ai_analyzer(content: str, signals: list[dict]) -> str:
    """AI-powered fraud analysis — imported lazily to avoid circular deps."""
    from app.services.ai_client import ask_ai

    signal_desc = "\n".join(
        f"- {s['type']}: matched {s['matched']}" for s in signals
    ) if signals else "No specific signals detected"

    prompt = f"""You are a fraud detection expert. Analyze if the following content is a scam targeting elderly people.

Content: {content[:500]}
Detected signals: {signal_desc}

Give 1-2 sentences of judgment and recommendation. Direct answer, no JSON."""
    result = await ask_ai(prompt, max_tokens=150)
    return result.strip() if result else ""


async def detect_fraud(content: str, region_code: str = "CN") -> dict:
    """Multi-signal fraud detection. Region-aware via pluggable FraudDetector.

    region_code: "CN" (Chinese scams), "XX" (international/US scams).
    """
    detector = get_fraud_detector(region_code)
    # Phase 1: rule-based signal matching (sync, fast)
    result = detector.detect_fraud(content)
    # Phase 2: AI reasoning (async, optional)
    if result["matched_signals"] or len(content) > 50:
        try:
            result["ai_reasoning"] = await _ai_analyzer(content, result["matched_signals"])
        except Exception:
            pass
    return result


def analyze_call_pattern(caller_history: list[dict], new_call: dict, region_code: str = "CN") -> dict:
    """Analyze call patterns for suspicious behavior. Region-aware."""
    detector = get_fraud_detector(region_code)
    return detector.analyze_call_pattern(caller_history, new_call)
