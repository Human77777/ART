import hashlib
import re
from typing import Iterable

import chromadb
from chromadb.api.types import Documents, EmbeddingFunction, Embeddings

from app.config import settings


class HashEmbeddingFunction(EmbeddingFunction[Documents]):
    def __call__(self, input: Documents) -> Embeddings:
        return [hash_embed(document) for document in input]


def hash_embed(text: str, dimensions: int = 384) -> list[float]:
    vector = [0.0] * dimensions
    tokens = re.findall(r"[A-Za-z0-9+#.-]+", text.lower())
    for token in tokens:
        digest = hashlib.md5(token.encode("utf-8")).hexdigest()
        index = int(digest[:8], 16) % dimensions
        vector[index] += 1.0

    norm = sum(value * value for value in vector) ** 0.5 or 1.0
    return [value / norm for value in vector]


class ResumeRAGService:
    def __init__(self) -> None:
        settings.chroma_path.mkdir(exist_ok=True)
        self.client = chromadb.PersistentClient(path=str(settings.chroma_path))
        self.collection = self.client.get_or_create_collection(
            name="resume_sections",
            embedding_function=HashEmbeddingFunction(),
        )

    def index_resume(self, analysis_key: str, resume_text: str) -> list[str]:
        chunks = chunk_resume(resume_text)
        ids = [f"{analysis_key}-{index}" for index in range(len(chunks))]
        metadatas = [{"analysis_key": analysis_key, "chunk_index": index} for index in range(len(chunks))]

        if chunks:
            self.collection.upsert(ids=ids, documents=chunks, metadatas=metadatas)
        return chunks

    def query_relevant_sections(
        self,
        analysis_key: str,
        query: str,
        limit: int = 4,
    ) -> list[str]:
        results = self.collection.query(
            query_texts=[query],
            n_results=limit,
            where={"analysis_key": analysis_key},
        )
        documents = results.get("documents") or [[]]
        return [document for document in documents[0] if document]


def chunk_resume(resume_text: str, max_chars: int = 900) -> list[str]:
    section_chunks = split_by_resume_sections(resume_text)
    chunks: list[str] = []
    for section in section_chunks:
        chunks.extend(split_long_text(section, max_chars=max_chars))
    return chunks


def split_by_resume_sections(text: str) -> list[str]:
    headings = re.compile(
        r"(?im)^(education|experience|work experience|projects|skills|technical skills|certifications|summary)\b.*$"
    )
    matches = list(headings.finditer(text))
    if not matches:
        return split_long_text(text, max_chars=900)

    sections: list[str] = []
    for index, match in enumerate(matches):
        start = match.start()
        end = matches[index + 1].start() if index + 1 < len(matches) else len(text)
        section = text[start:end].strip()
        if section:
            sections.append(section)
    return sections


def split_long_text(text: str, max_chars: int) -> list[str]:
    paragraphs = [paragraph.strip() for paragraph in text.split("\n") if paragraph.strip()]
    chunks: list[str] = []
    current = ""
    for paragraph in paragraphs:
        if len(current) + len(paragraph) + 1 <= max_chars:
            current = f"{current}\n{paragraph}".strip()
        else:
            if current:
                chunks.append(current)
            current = paragraph
    if current:
        chunks.append(current)
    return chunks


def join_sections(sections: Iterable[str]) -> str:
    return "\n\n".join(sections)
