import uuid


REASON_MESSAGES = {
    "no_relevant_chunks": "No relevant information was found in the knowledge base.",
    "low_confidence":     "The system was not confident enough to answer reliably.",
    "complaint_detected": "A complaint or sensitive issue was detected.",
}


def escalate_to_human(query: str, reason: str, session_id: str = None) -> dict:
    """
    Escalate the query to a human agent.
    Returns an escalation response dict.
    """
    if not session_id:
        session_id = str(uuid.uuid4())[:8]

    reason_msg = REASON_MESSAGES.get(reason, "This query requires human review.")

    message = (
        f"🔔 Your query has been escalated to a human agent.\n"
        f"Reason: {reason_msg}\n\n"
        f"A support specialist will respond shortly.\n"
        f"Session ID: {session_id}"
    )

    return {
        "answer": message,
        "escalated": True,
        "reason": reason,
        "session_id": session_id
    }


def inject_human_response(human_reply: str, session_id: str = None) -> dict:
    """
    Inject a human agent's response back into the conversation.
    """
    return {
        "answer": f"[Human Agent]: {human_reply}",
        "escalated": False,
        "session_id": session_id
    }
