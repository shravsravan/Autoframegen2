# rag/data_ingestion.py
from pathlib import Path
from typing import List

class DataIngestion:
    def __init__(self, chunk_size: int = 800, chunk_overlap: int = 128):
        self.chunk_size = chunk_size
        self.chunk_overlap = chunk_overlap

    def read_text_file(self, path: str) -> str:
        with open(path, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    def split_text(self, text: str) -> List[str]:
        if not text:
            return []
        chunks = []
        start = 0
        length = len(text)
        while start < length:
            end = min(start + self.chunk_size, length)
            chunk = text[start:end]
            chunks.append(chunk.strip())
            start = end - self.chunk_overlap
            if start < 0:
                start = 0
        return [c for c in chunks if c]

    def load_and_split(self, file_path: str) -> List[str]:
        ext = Path(file_path).suffix.lower()
        if ext in ['.txt', '.py', '.md', '.json']:
            text = self.read_text_file(file_path)
            return self.split_text(text)
        else:
            raise ValueError('Unsupported file type for load_and_split: ' + ext)
