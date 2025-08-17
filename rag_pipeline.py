import os
from typing import Dict, List, Optional

from dotenv import load_dotenv
from openai import OpenAI

from .embeddings import EmbeddingsGenerator
from .retriever import Retriever
from .vector_store import InMemoryVectorStore

# NOTE: framework_generator.py lives at project root (same level as app.py)
from framework_generator import FrameworkGenerator

load_dotenv()


class RagPipeline:
    """
    RAG pipeline that can:
      1) Answer questions using retrieved context
      2) Generate framework files (multi-language) and return {files, tree}
    """

    def __init__(self, retriever: Optional[Retriever] = None, model: Optional[str] = None):
        self.model = model or os.environ.get("OPENAI_MODEL", "gpt-4o-mini")
        api_key = os.environ.get("OPENAI_API_KEY")
        if not api_key:
            raise ValueError("OPENAI_API_KEY is not set in environment.")
        self.client = OpenAI(api_key=api_key)

        # Embeddings + retriever
        self.emb = EmbeddingsGenerator()
        if retriever is None:
            vector_store = InMemoryVectorStore()
            self.retriever = Retriever(vector_store, self.emb)
        else:
            self.retriever = retriever

        # Framework generator
        self.fwgen = FrameworkGenerator()  # selections optional

    # --------------------------
    # Public API used by routes
    # --------------------------

    def add_document(self, text: str) -> None:
        """Embed and add a single document into the vector store."""
        vector = self.emb.embed_query(text)
        self.retriever.vector_store.add(vector, text)

    def answer(self, question: str, top_k: int = 5):
        """
        If the question looks like a 'generate framework' request:
            -> return {"files": {...}, "tree": "..."}
        Else:
            -> return answer string from OpenAI using retrieved context.
        """
        # 1) Framework generation path
        lang_key = self._detect_language_key(question)
        if self._looks_like_framework_request(question):
            if not lang_key:
                # Sensible default if user didn't specify a language
                lang_key = "python"
            files = self._generate_framework_files(lang_key)
            tree = self._make_ascii_tree(sorted(list(files.keys())))
            return {"files": files, "tree": tree}

        # 2) Normal RAG answer flow
        docs = self.retriever.retrieve(question, k=top_k)
        context = "\n".join(docs) if docs else "No relevant documents found."

        try:
            response = self.client.chat.completions.create(
                model=self.model,
                messages=[
                    {
                        "role": "system",
                        "content": (
                            "You are a helpful assistant. Use the provided context to answer concisely and accurately. "
                            "If context is empty or unhelpful, answer from general knowledge and say when you are unsure."
                        ),
                    },
                    {"role": "user", "content": f"Context:\n{context}\n\nQuestion: {question}"},
                ],
                temperature=0.2,
                # max_tokens=800,  # optional
            )
            return response.choices[0].message.content.strip()
        except Exception as e:
            # Keep UI responsive with a readable error instead of a 500
            return (
                "I hit an error while generating the answer. "
                "Please verify your OPENAI_API_KEY and model settings. "
                f"Details: {e}"
            )

    # --------------------------
    # Internal helpers
    # --------------------------

    def _looks_like_framework_request(self, text: str) -> bool:
        text_l = (text or "").lower()
        triggers = [
            "generate a framework",
            "scaffold a framework",
            "create a framework",
            "framework template",
            "testing framework",
            "test framework",
            "automation framework",
            "project structure",
        ]
        return any(t in text_l for t in triggers) or (
            "framework" in text_l and ("create" in text_l or "generate" in text_l)
        )

    def _detect_language_key(self, text: str) -> Optional[str]:
        """
        Map user text to one of the supported language keys declared in FrameworkGenerator.supported_languages
        (e.g., 'python', 'java', 'dotnet', 'javascript', 'ruby', 'go', 'php', 'kotlin', 'swift', 'rust').
        """
        text_l = (text or "").lower()

        # Prefer explicit key match
        for key in getattr(self.fwgen, "supported_languages", {}).keys():
            if key in text_l:
                return key

        # Additional common aliases
        aliases = {
            "node": "javascript",
            "node.js": "javascript",
            "js": "javascript",
            "c#": "dotnet",
            "csharp": "dotnet",
            ".net": "dotnet",
            "dotnet": "dotnet",
        }
        for alias, key in aliases.items():
            if alias in text_l:
                return key

        return None

    def _generate_framework_files(self, lang_key: str) -> Dict[str, str]:
        """
        Use FrameworkGenerator to build an in-memory dict {path: content}.
        """
        files = self.fwgen.generate_template(lang_key)
        if not isinstance(files, dict) or not files:
            raise RuntimeError(
                f"FrameworkGenerator returned no files for language '{lang_key}'."
            )
        return files

    def _make_ascii_tree(self, paths: List[str]) -> str:
        """
        Take a list of relative file paths and produce an ASCII tree (like Unix 'tree' output).
        Example:
            project/
             ├── src/main/java/...
             └── src/test/java/...
        """
        # Build a nested dict structure from paths
        root = {}
        for p in paths:
            parts = p.replace("\\", "/").split("/")
            node = root
            for i, part in enumerate(parts):
                is_file = (i == len(parts) - 1) and ("." in part)
                if is_file:
                    node.setdefault("__files__", []).append(part)
                else:
                    node = node.setdefault(part, {})

        lines: List[str] = []

        def walk(d, prefix=""):
            # files first (if any), then folders (alpha)
            files = d.get("__files__", [])
            for idx, f in enumerate(sorted(files)):
                connector = "└── " if idx == len(files) - 1 and len(d.keys()) == 1 else "├── "
                lines.append(prefix + connector + f)

            # now folders
            folders = sorted(k for k in d.keys() if k != "__files__")
            for i, name in enumerate(folders):
                is_last = (i == len(folders) - 1)
                connector = "└── " if is_last else "├── "
                lines.append(prefix + connector + name + "/")
                walk(d[name], prefix + ("    " if is_last else "│   "))

        walk(root, "")
        # Put a synthetic top-level directory if there are multiple roots
        return "project/\n" + "\n".join(lines) if lines else "project/ (empty)"
