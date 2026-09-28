import os
from pathlib import Path
import chromadb
from sentence_transformers import SentenceTransformer

DEFAULT_RAG_DB_PATH = (
    Path.home()
    / "Documents"
    / "MyProjects"
    / "CV"
    / "First"
    / "chroma_db"
)


def get_rag_db_path():
    configured_path = os.getenv("RAG_DB_PATH")
    if configured_path:
        return Path(configured_path).expanduser()

    return DEFAULT_RAG_DB_PATH


def search_research(query, n_results=5):
    try:
        db_path = get_rag_db_path()
        if not db_path.exists():
            return (
                "Research search error: "
                f"RAG database not found at {db_path}"
            )

        embedding_model = SentenceTransformer(
            "all-MiniLM-L6-v2"
        )

        client = chromadb.PersistentClient(
            path=str(db_path)
        )

        collection = client.get_collection(
            name="research_papers"
        )

        query_embedding = embedding_model.encode(
            [query]
        )[0].tolist()

        results = collection.query(
            query_embeddings=[query_embedding],
            n_results=n_results,
        )

        documents = results.get("documents", [[]])[0]
        metadatas = results.get("metadatas", [[]])[0]

        if not documents:
            return "No relevant research passages found."

        formatted_results = []

        for document, metadata in zip(
            documents,
            metadatas,
        ):
            source = metadata.get(
                "source",
                "Unknown source",
            )

            page = metadata.get(
                "page",
                "Unknown page",
            )

            formatted_results.append(
                f"[Source: {source}, Page: {page}]\n"
                f"{document}"
            )

        return "\n\n".join(formatted_results)

    except Exception as error:
        return (
            "Research search error: "
            f"{error}"
        )
