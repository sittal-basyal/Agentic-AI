from pathlib import Path
from uuid import uuid4
import hashlib

from dotenv import load_dotenv
from langchain_community.document_loaders import PyPDFLoader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_google_genai import GoogleGenerativeAIEmbeddings
from langchain_chroma import Chroma

load_dotenv()


BASE_DIR = Path(__file__).resolve().parents[2]

CHROMA_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "User_data"


# Embedding model
embedding_model = GoogleGenerativeAIEmbeddings(
    model="gemini-embedding-001"
)


# Get existing or create new vector store
def get_vector_store():

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_PATH)
    )


# Ingest PDF into ChromaDB
def ingest_pdf(pdf_path, original_filename=None):

    pdf_path = Path(pdf_path)

    if not pdf_path.exists():
        raise FileNotFoundError(f"PDF not found: {pdf_path}")

    # Load PDF
    loader = PyPDFLoader(str(pdf_path))
    documents = loader.load()

    if not documents:
        raise ValueError("The uploaded PDF contains no readable pages.")

    # Split documents into chunks
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_documents(documents)

    if not chunks:
        raise ValueError("No readable text found in the PDF.")

    # Preserve the original uploaded filename
    filename = original_filename or pdf_path.name

    for chunk in chunks:
        chunk.metadata["source"] = filename

    # Connect to ChromaDB
    vector_store = get_vector_store()

    # Store embeddings and documents
    vector_store.add_documents(
        documents=chunks,
    )

    # Return the number of chunks stored (used by the frontend message)
    return len(chunks)