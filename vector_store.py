# rag/vector_store.py
import numpy as np

class VectorStore:
    """
    Base class for vector stores. Other vector stores
    (like FAISS, Chroma, Pinecone, etc.) can inherit from this.
    """
    def add(self, vector, text):
        raise NotImplementedError("add() must be implemented by subclass")

    def search(self, query_vector, k: int = 5, top_k: int | None = None, **kwargs):
        """
        Search API: accepts either 'k' or 'top_k' (or both). Subclasses should
        accept the same signature for compatibility.
        """
        raise NotImplementedError("search() must be implemented by subclass")


class InMemoryVectorStore(VectorStore):
    """
    Simple in-memory vector store for development and testing.
    Stores vectors as numpy arrays and uses dot-product similarity.
    """
    def __init__(self):
        self.data = []  # list of (vector(np.array), text)

    def add(self, vector, text):
        # Ensure we store as numpy arrays
        self.data.append((np.array(vector, dtype='float32'), text))

    def search(self, query_vector, k: int = 5, top_k: int | None = None, **kwargs):
        """
        Returns top-k matching texts for query_vector.
        Accepts either 'k' or 'top_k' as the number of results to return.
        """
        if not self.data:
            return []

        # Allow top_k to override k if provided
        n = top_k if top_k is not None else k
        if n <= 0:
            return []

        q = np.array(query_vector, dtype='float32')

        # Compute dot-product similarities
        sims = [(float(np.dot(q, vec)), text) for vec, text in self.data]

        # Sort by similarity descending
        sims.sort(key=lambda x: x[0], reverse=True)

        # Return top-n texts
        return [text for _, text in sims[:n]]
