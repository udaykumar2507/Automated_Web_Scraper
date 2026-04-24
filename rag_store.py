import chromadb
from chromadb.utils import embedding_functions
import json
import uuid
from datetime import datetime


class RAGStore:
    """
    Stores scraped records in ChromaDB as vector embeddings.
    Allows semantic search and question answering over past scrapes.
    """

    def __init__(self):
        # Local persistent ChromaDB — saves to ./chroma_store folder
        self.client = chromadb.PersistentClient(path="./chroma_store")

        # Use default sentence-transformers embeddings (free, local)
        self.ef = embedding_functions.DefaultEmbeddingFunction()

        self.collection = self.client.get_or_create_collection(
            name="scraped_data",
            embedding_function=self.ef
        )

    def store(self, records: list[dict], source_url: str, fields: list[str]) -> int:
        """
        Store scraped records into ChromaDB.
        Each record is converted to a readable text chunk and embedded.
        """
        if not records:
            return 0

        documents = []
        metadatas = []
        ids = []

        timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        for record in records:
            # Convert record to readable text for embedding
            text_parts = []
            for key, val in record.items():
                if key != "_source_page" and val:
                    text_parts.append(f"{key}: {val}")
            doc_text = " | ".join(text_parts)

            if not doc_text.strip():
                continue

            documents.append(doc_text)
            metadatas.append({
                "source_url": source_url,
                "fields": ", ".join(fields),
                "scraped_at": timestamp,
                "raw": json.dumps(record, ensure_ascii=False)[:500] #python dic to json string
            })
            ids.append(str(uuid.uuid4()))

        if documents:
            self.collection.add(
                documents=documents,
                metadatas=metadatas,
                ids=ids
            )

        return len(documents)

    def query(self, question: str, n_results: int = 5) -> list[dict]:
        """
        Search ChromaDB for records relevant to the question.
        Returns top matching documents with metadata.
        """
        total = self.collection.count()
        if total == 0:
            return []

        n_results = min(n_results, total)

        results = self.collection.query(
            query_texts=[question],
            n_results=n_results
        )

        hits = []
        for i, doc in enumerate(results["documents"][0]):
            hits.append({
                "text": doc,
                "source": results["metadatas"][0][i].get("source_url", ""),
                "scraped_at": results["metadatas"][0][i].get("scraped_at", ""),
                "distance": round(results["distances"][0][i], 4)
            })

        return hits

    def get_stats(self) -> dict:
        """Return basic stats about the stored data."""
        total = self.collection.count()
        return {"total_records": total}

    def clear(self):
        """Clear all stored data."""
        self.client.delete_collection("scraped_data")
        self.collection = self.client.get_or_create_collection(
            name="scraped_data",
            embedding_function=self.ef
        )
