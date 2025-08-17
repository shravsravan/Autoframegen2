import os
from openai import OpenAI

class EmbeddingsGenerator:
    def __init__(self, model=None):
        # Use model from .env or default to text-embedding-ada-002
        self.model = model or os.environ.get("RAG_EMBEDDING_MODEL", "text-embedding-ada-002")
        # Create OpenAI client using API key from environment
        self.client = OpenAI(api_key=os.environ.get("OPENAI_API_KEY"))

    def embed_query(self, text: str):
        """
        Generates an embedding for a single query string.
        """
        resp = self.client.embeddings.create(
            model=self.model,
            input=text
        )
        return resp.data[0].embedding

    def embed_documents(self, docs: list[str]):
        """
        Generates embeddings for a list of documents (strings).
        """
        resp = self.client.embeddings.create(
            model=self.model,
            input=docs
        )
        return [item.embedding for item in resp.data]
