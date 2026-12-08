from rag.vector_store import get_vector_store


def retrieve_documents(query: str):

    vector_store = get_vector_store()

    retriever = vector_store.as_retriever(
        search_type="mmr",
        search_kwargs={"k": 4}
    )

    return retriever.invoke(query)