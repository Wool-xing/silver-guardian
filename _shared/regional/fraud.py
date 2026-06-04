"""Regional fraud detection engines.

FraudDetector ABC → detect_fraud(content) → dict
Each region has its own scam signal definitions in the local language.
"""
import re
import logging
from abc import ABC, abstractmethod
from datetime import datetime, timezone

logger = logging.getLogger(__name__)

# ── China fraud signals ──────────────────────────────────────────

CN_FRAUD_SIGNALS = {
    "impersonation": {
        "keywords": ["公检法", "公安局", "检察院", "法院", "警官", "刑警", "网警", "经侦"],
        "patterns": ["涉嫌.*洗钱", "涉嫌.*诈骗", "通缉令", "逮捕令"],
        "severity": "critical",
        "explanation": "冒充公检法诈骗 — 公检法机关不会电话办案，不会要求转账到安全账户",
    },
    "safe_account": {
        "keywords": ["安全账户", "资金验证", "资金核查", "保证金账户"],
        "patterns": ["转到.*账户", "转账.*验证", "资金.*保护"],
        "severity": "critical",
        "explanation": "安全账户诈骗 — 不存在安全账户，任何要求转入安全账户的都是诈骗",
    },
    "lottery_prize": {
        "keywords": ["中奖", "中了大奖", "恭喜您中奖", "幸运观众", "特等奖"],
        "patterns": ["缴纳.*手续费", "领奖.*保证金", "税费.*缴纳"],
        "severity": "high",
        "explanation": "中奖诈骗 — 正规中奖无需先交费，任何先收费后领奖的都是诈骗",
    },
    "investment_scam": {
        "keywords": ["稳赚不赔", "内幕消息", "高回报", "理财导师", "荐股群", "数字货币投资", "区块链投资"],
        "patterns": ["日收益.*%", "月收益.*%", "翻倍", "保证.*收益"],
        "severity": "high",
        "explanation": "投资理财诈骗 — 天上不会掉馅饼，高收益承诺必是诈骗",
    },
    "fake_customer_service": {
        "keywords": ["客服退款", "订单异常", "快递丢失", "理赔中心", "退款中心"],
        "patterns": ["点击链接.*退款", "扫码.*退款", "验证码.*退款"],
        "severity": "high",
        "explanation": "冒充电商客服诈骗 — 正规退款会退回原支付账户，不会要求额外操作",
    },
    "medical_scam": {
        "keywords": ["特效药", "祖传秘方", "包治百病", "三甲医院教授", "免费体检", "健康讲座送礼品"],
        "patterns": ["限时.*优惠", "名额.*有限", "药到病除"],
        "severity": "high",
        "explanation": "医疗保健品诈骗 — 勿信包治百病宣传，购买药品认准正规渠道",
    },
    "family_emergency": {
        "keywords": ["你孩子", "你孙子", "出车祸", "被拘留", "急用钱", "住院手术费"],
        "patterns": ["我是.*老师", "我是.*医生", "我是.*警察", "赶紧.*转账"],
        "severity": "critical",
        "explanation": "冒充亲属诈骗 — 务必通过其他渠道核实亲属状况，不要急于转账",
    },
    "social_security": {
        "keywords": ["社保异常", "医保冻结", "社保卡停用", "养老金调整", "社保补贴"],
        "patterns": ["回复.*验证", "点击.*激活", "填写.*信息"],
        "severity": "high",
        "explanation": "社保医保诈骗 — 社保机构不会通过电话短信要求操作账户",
    },
}

CN_RECOMMENDATIONS = [
    "🚨 Immediately hang up / delete the message. Do NOT reply, click links, or transfer money.",
    "📞 Call 96110 (China Anti-Fraud Center) to verify.",
    "👨‍👩‍👧 Inform family members or community staff for help.",
]

# ── US / International fraud signals ──────────────────────────────

INTL_FRAUD_SIGNALS = {
    "irs_scam": {
        "keywords": ["IRS", "Internal Revenue Service", "tax warrant", "arrest warrant", "back taxes"],
        "patterns": ["pay.*now", "gift card", "apple.*card", "google.*play card"],
        "severity": "critical",
        "explanation": "IRS impersonation — the IRS will never call demanding immediate payment with gift cards.",
    },
    "tech_support": {
        "keywords": ["microsoft", "windows", "apple support", "virus detected", "your computer", "refund"],
        "patterns": ["remote.*access", "teamviewer", "anydesk", "logmein"],
        "severity": "high",
        "explanation": "Tech support scam — legitimate companies don't call unsolicited about computer problems.",
    },
    "grandparent_scam": {
        "keywords": ["grandma", "grandpa", "grandson", "granddaughter", "arrested", "accident", "lawyer", "bail"],
        "patterns": ["need.*money", "send.*cash", "western union", "moneygram"],
        "severity": "critical",
        "explanation": "Grandparent scam — verify by calling the family member directly on their known number.",
    },
    "romance_scam": {
        "keywords": ["love", "darling", "military", "overseas", "deployed", "oil rig"],
        "patterns": ["send.*money", "bank.*account", "help.*transfer"],
        "severity": "high",
        "explanation": "Romance scam — never send money to someone you haven't met in person.",
    },
    "lottery_sweepstakes": {
        "keywords": ["congratulations", "winner", "sweepstakes", "publishers clearing house", "lottery"],
        "patterns": ["processing.*fee", "tax.*before", "claim.*prize"],
        "severity": "high",
        "explanation": "Lottery/sweepstakes scam — you can't win a contest you didn't enter; never pay to claim a prize.",
    },
    "social_security_scam": {
        "keywords": ["social security", "SSN", "suspended", "benefits suspended", "national police"],
        "patterns": ["confirm.*number", "verify.*identity", "press.*1"],
        "severity": "high",
        "explanation": "SSA impersonation — the Social Security Administration will never threaten to suspend your number.",
    },
    "utility_scam": {
        "keywords": ["electric company", "power shut off", "water company", "disconnect"],
        "patterns": ["immediate.*payment", "prepaid.*card"],
        "severity": "high",
        "explanation": "Utility scam — utility companies send multiple written notices before disconnection, never demand gift cards.",
    },
    "phishing_bank": {
        "keywords": ["bank security", "account compromised", "unauthorized transaction", "verify account"],
        "patterns": ["click.*link", "login.*confirm", "update.*information"],
        "severity": "high",
        "explanation": "Bank phishing — call your bank directly using the number on the back of your card.",
    },
}

INTL_RECOMMENDATIONS = [
    "Hang up or delete the message immediately. Do not respond or click links.",
    "Report to FTC at ReportFraud.ftc.gov or call 1-877-382-4357.",
    "Contact your bank directly if you shared any financial information.",
]


class FraudDetector(ABC):
    """Abstract fraud detector. Subclass per region with localized signals."""

    @abstractmethod
    def detect_fraud(self, content: str, ai_analyzer=None) -> dict:
        """Analyze content for fraud signals. Returns {is_fraud, risk_level, matched_signals, ...}."""
        ...

    @abstractmethod
    def analyze_call_pattern(self, caller_history: list[dict], new_call: dict) -> dict:
        """Analyze call patterns for suspicious behavior."""
        ...

    @abstractmethod
    def get_region_code(self) -> str:
        ...


class _BaseFraudDetector(FraudDetector):
    """Shared logic for rule-based signal matching with weighted risk scoring."""

    signals: dict
    recommendations: list[str]

    # Severity weight mapping for composite scoring
    SEVERITY_WEIGHTS = {"critical": 40, "high": 20, "medium": 10, "low": 5}

    def calculate_risk_score(self, matched_signals: list[dict], content: str = "",
                              call_pattern_suspicious: bool = False) -> int:
        """Composite 0-100 risk score from matched signals + content heuristics."""
        score = 0

        # Signal-based scoring
        for s in matched_signals:
            weight = self.SEVERITY_WEIGHTS.get(s.get("severity", "low"), 5)
            match_count = len(s.get("matched", []))
            score += min(weight * match_count, 60)  # Cap per signal type

        # Content heuristics
        url_count = len(re.findall(r'https?://[^\s]+', content))
        if url_count > 0:
            score += min(url_count * 10, 20)  # URLs in message = suspicious

        # Shortened URL detection
        short_urls = re.findall(r'(?:bit\.ly|t\.cn|ow\.ly|tinyurl|is\.gd|goo\.gl)/[^\s]+', content)
        if short_urls:
            score += 15  # Shortened URLs often hide phishing

        # Urgency keywords (independent of regional signals)
        urgency = re.findall(r'(?:立即|马上|赶快|赶紧|限时|倒计时|最后|过期|冻结)', content)
        if urgency:
            score += min(len(urgency) * 5, 15)

        # Money transfer indicators
        money_words = re.findall(r'(?:转账|汇款|打钱|支付宝|微信.*转|银行卡.*转)', content)
        if money_words:
            score += min(len(money_words) * 8, 20)

        if call_pattern_suspicious:
            score += 15

        return min(score, 100)

    def analyze_phone_number(self, phone: str) -> dict:
        """Check if phone number matches known scam patterns."""
        flags = []

        # Spoofed official numbers (e.g., 110, 12345)
        if re.match(r'^\+?\d{0,3}1[10]\d{0,2}$', phone.replace(' ', '')):
            flags.append({"type": "spoofed_official", "detail": "Number resembles emergency/official line"})

        # International numbers targeting domestic users
        if phone.startswith('+') and not phone.startswith('+86'):
            flags.append({"type": "international_caller", "detail": "International number"})

        # Premium rate numbers
        if re.match(r'^(?:1[689]\d|400|800)', phone.replace(' ', '').replace('+86', '')):
            flags.append({"type": "premium_or_tollfree", "detail": "Premium-rate or toll-free number"})

        return {
            "is_suspicious": len(flags) > 0,
            "flags": flags,
            "normalized": re.sub(r'[\s\-\(\)\+]', '', phone),
        }

    def detect_fraud(self, content: str, ai_analyzer=None) -> dict:
        if not content or len(content) < 3:
            return {"is_fraud": False, "risk_level": "low", "matched_signals": [], "ai_reasoning": "", "recommendations": []}

        matched_signals = []
        risk = "low"

        for signal_name, signal_def in self.signals.items():
            matches = []
            for kw in signal_def.get("keywords", []):
                if kw.lower() in content.lower():
                    matches.append(kw)
            for pattern in signal_def.get("patterns", []):
                if re.search(pattern, content, re.IGNORECASE):
                    matches.append(pattern)

            if matches:
                matched_signals.append({
                    "type": signal_name,
                    "severity": signal_def["severity"],
                    "matched": matches,
                    "explanation": signal_def["explanation"],
                })
                if signal_def["severity"] == "critical":
                    risk = "high"
                elif signal_def["severity"] == "high" and risk != "high":
                    risk = "medium"

        risk_score = self.calculate_risk_score(matched_signals, content)
        # Map score to level
        if risk_score >= 80:
            risk = "critical"
        elif risk_score >= 50:
            risk = "high"
        elif risk_score >= 25:
            risk = "medium"
        else:
            risk = "low"

        ai_reasoning = ""
        if ai_analyzer and (matched_signals or len(content) > 50):
            try:
                ai_reasoning = ai_analyzer(content, matched_signals)
            except Exception:
                pass

        recs = list(self.recommendations)
        if matched_signals:
            if any(s["type"] in ("safe_account", "irs_scam") for s in matched_signals):
                recs.append("⚠️ Do NOT send money or share account details with this caller.")
            if any(s["type"] in ("family_emergency", "grandparent_scam") for s in matched_signals):
                recs.append("📱 Contact the family member directly on their known number to verify.")
            if any(s["type"] in ("medical_scam",) for s in matched_signals):
                recs.append("💊 Only purchase medications from licensed pharmacies and hospitals.")

        return {
            "is_fraud": risk != "low",
            "risk_level": risk,
            "risk_score": risk_score,
            "matched_signals": matched_signals,
            "signal_count": len(matched_signals),
            "ai_reasoning": ai_reasoning,
            "recommendations": recs,
            "analyzed_at": datetime.now(timezone.utc).isoformat(),
        }

    def analyze_call_pattern(self, caller_history: list[dict], new_call: dict) -> dict:
        suspicious = False
        reasons = []
        risk_score = 0

        phone = new_call.get("phone", "")
        duration = new_call.get("duration", 0)
        hour = new_call.get("hour", 12)
        known_numbers = {c.get("phone") for c in caller_history}

        # Phone number analysis
        phone_analysis = self.analyze_phone_number(phone)
        if phone_analysis["is_suspicious"]:
            suspicious = True
            risk_score += 20
            for flag in phone_analysis["flags"]:
                reasons.append(f"{flag['detail']} ({flag['type']})")

        # Unknown caller — first time
        if phone and phone not in known_numbers:
            suspicious = True
            risk_score += 10
            reasons.append("Unknown number — first-time caller")

        # Long call from unknown number (scammers keep elderly on the phone)
        if duration > 300 and phone not in known_numbers:
            suspicious = True
            risk_score += 15
            reasons.append(f"Long call ({duration}s) from unknown number — possible manipulation")

        # Repeated calls from same unknown number in short time window
        if phone and phone not in known_numbers:
            recent_from_this = [
                c for c in caller_history
                if c.get("phone") == phone
            ]
            if len(recent_from_this) >= 3:
                suspicious = True
                risk_score += 25
                reasons.append(f"Repeated calls ({len(recent_from_this)}x) from same unknown number — harassment pattern")

        # Unusual hours (elderly targeted during vulnerable hours)
        if hour >= 21 or hour < 7:
            suspicious = True
            risk_score += 15
            reasons.append(f"Unusual hour ({hour}:00) — elderly targeted during vulnerable times")

        # Very short calls (<5s) from unknown numbers (robocall/verification)
        if duration < 5 and phone not in known_numbers:
            suspicious = True
            risk_score += 5
            reasons.append("Very short call — possible robocall or number verification")

        # Silent/missed calls from unknown international numbers
        if duration == 0 and phone.startswith('+') and not phone.startswith('+86'):
            suspicious = True
            risk_score += 15
            reasons.append("Missed international call — wangiri (one-ring) scam pattern")

        # Determine risk level from score
        if risk_score >= 50:
            level = "high"
        elif risk_score >= 25:
            level = "medium"
        else:
            level = "low"

        recommendation = ""
        if risk_score >= 50:
            recommendation = "⚠️ High-risk call detected. Block this number and report to 96110."
        elif risk_score >= 25:
            recommendation = "Suspicious call. Consider blocking and notifying family members."
        elif suspicious:
            recommendation = "Exercise caution. Do not share sensitive information."

        return {
            "is_suspicious": suspicious or risk_score >= 25,
            "risk_level": level,
            "risk_score": risk_score,
            "reasons": reasons,
            "phone_analysis": phone_analysis,
            "recommendation": recommendation,
        }


class ChinaFraudDetector(_BaseFraudDetector):
    signals = CN_FRAUD_SIGNALS
    recommendations = CN_RECOMMENDATIONS

    def get_region_code(self) -> str:
        return "CN"


class DefaultFraudDetector(_BaseFraudDetector):
    signals = INTL_FRAUD_SIGNALS
    recommendations = INTL_RECOMMENDATIONS

    def get_region_code(self) -> str:
        return "XX"


_DETECTORS: dict[str, FraudDetector] = {
    "CN": ChinaFraudDetector(),
    "XX": DefaultFraudDetector(),
}


def get_fraud_detector(region_code: str = "XX") -> FraudDetector:
    return _DETECTORS.get(region_code, _DETECTORS["XX"])
