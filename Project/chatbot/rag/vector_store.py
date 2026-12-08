from pathlib import Path
from langchain_chroma import Chroma

from rag.embeddings import get_embedding_model


BASE_DIR = Path(__file__).resolve().parents[1]

CHROMA_PATH = BASE_DIR / "chroma_db"
COLLECTION_NAME = "User_data"

embedding_model = get_embedding_model()


def get_vector_store():

    return Chroma(
        collection_name=COLLECTION_NAME,
        embedding_function=embedding_model,
        persist_directory=str(CHROMA_PATH)
    )