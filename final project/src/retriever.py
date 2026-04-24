def retrieve_chunks(vectorstore, query, k=10):
    """
    Retrieve top-k similar chunks
    """
    results = vectorstore.similarity_search(query, k=k)
    return results
