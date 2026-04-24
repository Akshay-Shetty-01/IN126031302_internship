from src.loader import load_pdf
from src.chunker import chunk_documents
from src.embeddings import load_or_create_vectorstore
from src.graph import build_graph


def build_rag_pipeline(file_path: str):
    documents = load_pdf(file_path)
    chunks = chunk_documents(documents)
    vectorstore = load_or_create_vectorstore(chunks)
    return vectorstore


def generate_answer(vectorstore, query: str, session_id: str = None) -> dict:
    """
    Run a query through the full LangGraph pipeline.
    Returns a result dict with answer, intent, escalated flag, etc.
    """
    graph = build_graph(vectorstore)

    initial_state = {
        "query":             query,
        "session_id":        session_id,
        "intent":            "",
        "confidence":        1.0,
        "chunks":            [],
        "context":           "",
        "escalate":          False,
        "escalation_reason": "",
        "answer":            "",
        "escalated":         False,
        "error":             None,
    }

    result = graph.invoke(initial_state)
    return result
