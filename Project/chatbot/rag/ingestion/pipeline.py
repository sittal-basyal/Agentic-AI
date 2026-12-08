from pathlib import Path

from rag.ingestion.loader import load_pdf
from rag.ingestion.splitter import split_documents
from rag.vector_store import get_vector_store


def ingest_pdf(pdf_path, original_filename=None):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    documents = load_pdf(pdf_path)

    if not documents:
        raise ValueError("The uploaded PDF contains no readable pages.")

    chunks = split_documents(documents)

    if not chunks:
        raise ValueError("No readable text found in the PDF.")

    filename = original_filename or pdf_path.name

    for chunk in chunks:
        chunk.metadata["source"] = filename

    vector_store = get_vector_store()

    vector_store.add_documents(documents=chunks)

    return len(chunks)