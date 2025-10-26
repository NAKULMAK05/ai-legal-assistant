import os
from typing import List, Dict, Any, Optional
import chromadb
from chromadb.utils.embedding_functions import SentenceTransformerEmbeddingFunction


class ChromaClient:
    def __init__(self) -> None:
        self.persist_dir = os.getenv("CHROMA_DIR", "./chroma")
        self.collection_name = "ipc_sections"
        self.client = chromadb.PersistentClient(path=self.persist_dir)
        model_name = os.getenv("EMBEDDING_MODEL", "all-MiniLM-L6-v2")
        self.embedder = SentenceTransformerEmbeddingFunction(model_name=model_name)
        self.collection = self.client.get_or_create_collection(
            name=self.collection_name,
            metadata={"hnsw:space": "cosine"},
            embedding_function=self.embedder,
        )

    async def query(self, query: str, top_k: int = 8) -> List[Dict[str, Any]]:
        results = self.collection.query(query_texts=[query], n_results=top_k)
        items: List[Dict[str, Any]] = []
        for ids, docs, metas in zip(results.get("ids", [[]])[0], results.get("documents", [[]])[0], results.get("metadatas", [[]])[0]):
            item = {"id": ids}
            if metas:
                item.update(metas)
            item["text"] = docs
            items.append(item)
        return items

    async def upsert_many(self, ids: List[str], texts: List[str], metadatas: List[Dict[str, Any]]) -> int:
        self.collection.upsert(ids=ids, documents=texts, metadatas=metadatas)
        return len(ids)

    async def count(self) -> int:
        try:
            return self.collection.count()
        except Exception:
            return 0

    async def get_section(self, section: str) -> Optional[Dict[str, Any]]:
        try:
            res = self.collection.get(ids=[f"ipc-{section}"])
            if res and res.get("ids"):
                idx = 0
                return {
                    "id": res["ids"][idx],
                    "text": res["documents"][idx],
                    **(res["metadatas"][idx] or {}),
                }
        except Exception:
            return None
        return None
