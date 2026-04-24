from langgraph.graph import StateGraph, END
from src.retriever import retrieve_chunks
from src.router import detect_intent, should_escalate
from src.hitl import escalate_to_human
from src.llm import call_llm


def build_graph(vectorstore):
    """
    Build and compile the LangGraph workflow.

    Nodes:
        input_node    → validate + detect intent
        retrieve_node → fetch top-k chunks from ChromaDB
        route_node    → decide: answer or escalate
        generate_node → call LLM with context
        hitl_node     → escalate to human agent

    Flow:
        input_node → retrieve_node → route_node
                                         ├── answer   → generate_node → END
                                         └── escalate → hitl_node     → END
    """

    # ── Node 1: input_node ──────────────────────────────────
    def input_node(state: dict) -> dict:
        query = state.get("query", "").strip()

        if not query:
            state["error"] = "Empty query"
            state["intent"] = "unknown"
            state["confidence"] = 0.0
            return state

        intent, confidence = detect_intent(query)
        state["intent"] = intent
        state["confidence"] = confidence
        state["error"] = None
        return state

    # ── Node 2: retrieve_node ───────────────────────────────
    def retrieve_node(state: dict) -> dict:
        if state.get("error"):
            state["chunks"] = []
            state["context"] = ""
            return state

        query = state["query"]
        docs = retrieve_chunks(vectorstore, query, k=10)

        state["chunks"] = docs
        state["context"] = "\n".join([doc.page_content for doc in docs])
        return state

    # ── Node 3: route_node ──────────────────────────────────
    def route_node(state: dict) -> dict:
        intent = state.get("intent", "unknown")
        confidence = state.get("confidence", 1.0)
        num_chunks = len(state.get("chunks", []))

        escalate, reason = should_escalate(intent, confidence, num_chunks)

        state["escalate"] = escalate
        state["escalation_reason"] = reason
        return state

    # ── Node 4a: generate_node ──────────────────────────────
    def generate_node(state: dict) -> dict:
        context = state.get("context", "")
        query = state["query"]

        prompt = f"""You are a helpful customer support assistant.
Answer based on the context below.
If the answer is partially available, try to explain.

Context:
{context}

Question: {query}
"""

        try:
            answer = call_llm(prompt)
            state["answer"] = answer
            state["escalated"] = False
        except Exception as e:
            state["answer"] = f"Error generating answer: {str(e)}"
            state["escalated"] = False

        return state

    # ── Node 4b: hitl_node ──────────────────────────────────
    def hitl_node(state: dict) -> dict:
        query = state["query"]
        reason = state.get("escalation_reason", "unknown")
        session_id = state.get("session_id", None)

        result = escalate_to_human(query, reason, session_id)

        state["answer"] = result["answer"]
        state["escalated"] = True
        state["session_id"] = result["session_id"]
        return state

    # ── Conditional edge ────────────────────────────────────
    def route_decision(state: dict) -> str:
        return "escalate" if state.get("escalate") else "answer"

    # ── Build graph ─────────────────────────────────────────
    graph = StateGraph(dict)

    graph.add_node("input_node",    input_node)
    graph.add_node("retrieve_node", retrieve_node)
    graph.add_node("route_node",    route_node)
    graph.add_node("generate_node", generate_node)
    graph.add_node("hitl_node",     hitl_node)

    graph.set_entry_point("input_node")
    graph.add_edge("input_node",    "retrieve_node")
    graph.add_edge("retrieve_node", "route_node")

    graph.add_conditional_edges(
        "route_node",
        route_decision,
        {
            "answer":   "generate_node",
            "escalate": "hitl_node",
        }
    )

    graph.add_edge("generate_node", END)
    graph.add_edge("hitl_node",     END)

    return graph.compile()
