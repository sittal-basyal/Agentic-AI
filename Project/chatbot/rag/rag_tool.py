from langchain.tools import tool

from rag.retriever import retrieve_documents


@tool
def rag_tool(query: str) -> str:
    """Search uploaded PDF documents and retrieve relevant information."""

    docs = retrieve_documents(query)

    if not docs:
        return "No relevant context found in uploaded documents."

    results = []

    for doc in docs:

        page = doc.metadata.get("page")
        page_number = page + 1 if isinstance(page, int) else "Unknown"

        results.append(
            f"""
Source: {doc.metadata.get('source', 'Unknown')}
Page: {page_number}

Content:
{doc.page_content}
"""
        )

    return "\n\n".join(results)