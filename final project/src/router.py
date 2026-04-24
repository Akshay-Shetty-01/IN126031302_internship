ESCALATION_KEYWORDS = [
    "refund", "lawsuit", "legal", "fraud", "scam", "broken",
    "angry", "terrible", "horrible", "data breach",
    "stolen", "dispute", "unacceptable", "cheating", "complaint"
]

FAQ_KEYWORDS = [
    # Generic question words
    "how", "what", "when", "where", "explain", "define",
    "tell me", "describe", "does", "can", "steps", "process", "why",
    "is", "are", "do", "which", "who", "will", "would", "should",

    # Gym-specific keywords
    "gym", "open", "close", "timing", "hours", "time",
    "membership", "plan", "price", "cost", "fee", "charge", "pay",
    "basic", "standard", "premium", "elite",
    "trainer", "training", "personal", "coach",
    "yoga", "zumba", "hiit", "class", "classes", "session",
    "freeze", "pause", "cancel", "upgrade", "renew", "extend",
    "steam", "locker", "parking", "facilities",
    "nutrition", "diet", "cardio", "workout", "exercise",
    "student", "discount", "offer",
    "guest", "entry", "shoes", "card", "lost",
    "emi", "installment", "activate", "activation",
    "join", "register", "enroll", "sign up",
    "holiday", "sunday", "saturday", "monday", "weekend",
    "morning", "evening", "night",
    "available", "allowed", "permitted",
]


def detect_intent(query: str):
    """
    Detect intent from query.
    Returns (intent, confidence)
    """
    q = query.lower()

    for kw in ESCALATION_KEYWORDS:
        if kw in q:
            return "complaint", 0.4

    for kw in FAQ_KEYWORDS:
        if kw in q:
            return "faq", 0.9

    # Short queries are likely gym questions too — give benefit of doubt
    if len(q.split()) <= 5:
        return "faq", 0.75

    return "unknown", 0.5


def should_escalate(intent: str, confidence: float, num_chunks: int) -> tuple:
    """
    Decide whether to escalate to HITL or answer directly.
    Returns (escalate: bool, reason: str)
    """
    if num_chunks == 0:
        return True, "no_relevant_chunks"

    if confidence < 0.5:           # lowered from 0.6 → 0.5
        return True, "low_confidence"

    if intent == "complaint":
        return True, "complaint_detected"

    return False, ""