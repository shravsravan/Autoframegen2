# rag/retriever.py
from typing import List
from .vector_store import VectorStore
from .embeddings import EmbeddingsGenerator

class Retriever:
    """
    Retriever wraps a vector store + embeddings generator.
    Exposes .vector_store (and .vs alias) so other code can call add/search consistently.
    """
    def __init__(self, vector_store: VectorStore, emb_gen: EmbeddingsGenerator):
        self.vector_store = vector_store
        # alias kept for backward-compatibility
        self.vs = vector_store
        self.emb = emb_gen

    def retrieve(self, query: str, k: int = 4) -> List[str]:
        """
        Embed the query and ask the vector store for top-k results.
        Accepts parameter name 'k' to match callers that use that arg.
        """
        q_emb = self.emb.embed_query(query)
        return self.vector_store.search(q_emb, k=k)
