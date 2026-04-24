from src.rag_pipeline import build_rag_pipeline, generate_answer

def main():
    vectorstore = build_rag_pipeline("data/innomatics_gym_rag_dataset.pdf")

    while True:
        query = input("\nAsk a question (or type 'exit'): ")

        if query.lower() == "exit":
            break

        result = generate_answer(vectorstore, query)

        print("\nAnswer:\n", result["answer"])

        if result.get("escalated"):
            print(f"\n[Escalated] Session ID: {result.get('session_id', 'N/A')}")
        else:
            print(f"\n[Intent: {result.get('intent', 'N/A')} | Confidence: {result.get('confidence', 0):.2f}]")


if __name__ == "__main__":
    main()
