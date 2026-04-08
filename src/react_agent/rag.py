from __future__ import annotations

import json
import os
from functools import lru_cache
from pathlib import Path
from typing import Any, Dict, List, Optional

from langchain_community.document_loaders import TextLoader
from langchain_community.vectorstores import FAISS
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_text_splitters import MarkdownHeaderTextSplitter

_BASE = Path(__file__).parent.parent.parent
DATA_DIR = _BASE / "data_vf" / "data"
SPECS_MD = DATA_DIR / "vinfast_specs.md"
SPECS_JSON = DATA_DIR / "vinfast_spec.json"
FAISS_INDEX_DIR = DATA_DIR / "faiss_index"

EMBED_MODEL = "sentence-transformers/all-MiniLM-L6-v2"


@lru_cache(maxsize=1)
def _get_embeddings() -> HuggingFaceEmbeddings:
    return HuggingFaceEmbeddings(
        model_name=EMBED_MODEL,
        model_kwargs={"device": "cpu"},
        encode_kwargs={"normalize_embeddings": True},
    )


@lru_cache(maxsize=1)
def get_vinfast_vectorstore() -> FAISS:
    embeddings = _get_embeddings()

    if FAISS_INDEX_DIR.exists():
        return FAISS.load_local(
            str(FAISS_INDEX_DIR),
            embeddings,
            allow_dangerous_deserialization=True,
        )

    raw_text = SPECS_MD.read_text(encoding="utf-8")

    splitter = MarkdownHeaderTextSplitter(
        headers_to_split_on=[
            ("#", "section"),
            ("##", "subsection"),
            ("###", "subsubsection"),
        ],
        strip_headers=False,
    )
    docs = splitter.split_text(raw_text)

    for doc in docs:
        doc.metadata["source"] = "vinfast_specs.md"

    vectorstore = FAISS.from_documents(docs, embeddings)
    FAISS_INDEX_DIR.mkdir(parents=True, exist_ok=True)
    vectorstore.save_local(str(FAISS_INDEX_DIR))
    return vectorstore


def _sync_similarity_search(query: str, k: int = 4) -> List[Any]:
    vs = get_vinfast_vectorstore()
    return vs.similarity_search(query, k=k)


def query_vinfast_rag(query: str, k: int = 4) -> str:
    results = _sync_similarity_search(query, k)
    chunks = [f"[{doc.metadata.get('subsection', doc.metadata.get('section', ''))}]\n{doc.page_content}" for doc in results]
    return "\n\n---\n\n".join(chunks)


async def query_vinfast_rag_async(query: str, k: int = 4) -> str:
    import asyncio

    results = await asyncio.to_thread(_sync_similarity_search, query, k)
    chunks = [f"[{doc.metadata.get('subsection', doc.metadata.get('section', ''))}]\n{doc.page_content}" for doc in results]
    return "\n\n---\n\n".join(chunks)


@lru_cache(maxsize=1)
def _load_vinfast_json() -> Dict[str, Any]:
    with open(SPECS_JSON, encoding="utf-8") as f:
        return json.load(f)


def query_vinfast_json(model_name: str) -> Optional[Dict[str, Any]]:
    data = _load_vinfast_json()
    needle = model_name.lower()
    for m in data.get("models", []):
        if needle in m["name"].lower():
            return m
    return None


def list_vinfast_models() -> List[str]:
    data = _load_vinfast_json()
    return [m["name"] for m in data.get("models", [])]
