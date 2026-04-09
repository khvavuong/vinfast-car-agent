from __future__ import annotations

import argparse
import hashlib
from pathlib import Path
from typing import Dict, List, Tuple

from qdrant_client import QdrantClient
from qdrant_client.http import models
from sentence_transformers import SentenceTransformer

BASE_DIR = Path(__file__).resolve().parent.parent
DEFAULT_CONTEXT_DIR = BASE_DIR / "data_vf" / "data" / "context"
DEFAULT_COLLECTION = "vinfast_context_summaries"
DEFAULT_MODEL_NAME = "sentence-transformers/all-MiniLM-L6-v2"


def iter_markdown_files(context_dir: Path) -> List[Path]:
    return sorted([p for p in context_dir.glob("*.md") if p.is_file()])


def parse_filename_metadata(file_name: str) -> Dict[str, str]:
    stem = Path(file_name).stem
    parts = stem.rsplit("_", maxsplit=2)
    if len(parts) == 3:
        thread_id, date_part, time_part = parts
        return {
            "thread_id": thread_id,
            "timestamp": f"{date_part}_{time_part}",
        }
    return {
        "thread_id": "unknown",
        "timestamp": "unknown",
    }


def chunk_text(text: str, max_chars: int = 900, overlap: int = 120) -> List[str]:
    text = text.strip()
    if not text:
        return []

    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    chunks: List[str] = []
    current = ""

    for para in paragraphs:
        candidate = para if not current else f"{current}\n\n{para}"
        if len(candidate) <= max_chars:
            current = candidate
            continue

        if current:
            chunks.append(current)

        if len(para) <= max_chars:
            current = para
            continue

        start = 0
        while start < len(para):
            end = start + max_chars
            piece = para[start:end]
            if piece:
                chunks.append(piece)
            if end >= len(para):
                break
            start = end - overlap
        current = ""

    if current:
        chunks.append(current)

    return chunks


def build_points(
    files: List[Path],
    model: SentenceTransformer,
    chunk_size: int,
    chunk_overlap: int,
) -> Tuple[List[models.PointStruct], int]:
    points: List[models.PointStruct] = []
    total_chunks = 0

    for file_path in files:
        content = file_path.read_text(encoding="utf-8", errors="ignore")
        chunks = chunk_text(content, max_chars=chunk_size, overlap=chunk_overlap)
        if not chunks:
            continue

        vectors = model.encode(chunks, normalize_embeddings=True)
        file_meta = parse_filename_metadata(file_path.name)

        for idx, (chunk, vector) in enumerate(zip(chunks, vectors, strict=False)):
            raw_id = f"{file_path.name}:{idx}"
            point_id = int(hashlib.md5(raw_id.encode("utf-8")).hexdigest()[:16], 16)
            payload = {
                "source": file_path.name,
                "source_path": str(file_path),
                "chunk_index": idx,
                "text": chunk,
                **file_meta,
            }
            points.append(
                models.PointStruct(
                    id=point_id,
                    vector=vector.tolist(),
                    payload=payload,
                )
            )
            total_chunks += 1

    return points, total_chunks


def ensure_collection(client: QdrantClient, collection_name: str, vector_size: int) -> None:
    collections = client.get_collections().collections
    exists = any(c.name == collection_name for c in collections)

    if not exists:
        client.create_collection(
            collection_name=collection_name,
            vectors_config=models.VectorParams(
                size=vector_size,
                distance=models.Distance.COSINE,
            ),
        )


def filter_existing_points(
    client: QdrantClient,
    collection_name: str,
    points: List[models.PointStruct],
    batch_size: int,
) -> Tuple[List[models.PointStruct], int]:
    existing_ids = set()

    for start in range(0, len(points), batch_size):
        batch = points[start : start + batch_size]
        batch_ids = [p.id for p in batch]
        if not batch_ids:
            continue

        found_points = client.retrieve(
            collection_name=collection_name,
            ids=batch_ids,
            with_payload=False,
            with_vectors=False,
        )
        for found in found_points:
            existing_ids.add(found.id)

    new_points = [p for p in points if p.id not in existing_ids]
    return new_points, len(existing_ids)


def ingest_context_to_qdrant(
    context_dir: Path,
    collection_name: str,
    qdrant_url: str,
    model_name: str,
    chunk_size: int,
    chunk_overlap: int,
    batch_size: int,
) -> None:
    if not context_dir.exists():
        raise FileNotFoundError(f"Khong tim thay thu muc context: {context_dir}")

    files = iter_markdown_files(context_dir)
    if not files:
        raise FileNotFoundError(f"Khong tim thay file .md trong: {context_dir}")

    print(f"Dang tai model embedding: {model_name}")
    model = SentenceTransformer(model_name)
    vector_size = model.get_sentence_embedding_dimension()

    print(f"Ket noi Qdrant: {qdrant_url}")
    client = QdrantClient(url=qdrant_url)
    ensure_collection(client, collection_name, vector_size)

    points, total_chunks = build_points(
        files=files,
        model=model,
        chunk_size=chunk_size,
        chunk_overlap=chunk_overlap,
    )

    if not points:
        print("Khong co du lieu de upsert.")
        return

    points_to_upsert, skipped_count = filter_existing_points(
        client=client,
        collection_name=collection_name,
        points=points,
        batch_size=batch_size,
    )

    if not points_to_upsert:
        print(
            f"Tat ca {len(points)} points da ton tai trong collection {collection_name}. Bo qua upsert."
        )
        return

    print(
        f"Tim thay {len(files)} file, tao {total_chunks} chunks. "
        f"Trung ID: {skipped_count}. Dang upsert {len(points_to_upsert)} points vao collection: {collection_name}"
    )

    for start in range(0, len(points_to_upsert), batch_size):
        end = start + batch_size
        client.upsert(
            collection_name=collection_name,
            points=points_to_upsert[start:end],
        )

    print("Hoan tat ingest context summaries len Qdrant.")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Day context summaries (.md) len Qdrant voi embedding all-MiniLM-L6-v2"
    )
    parser.add_argument(
        "--context-dir",
        type=Path,
        default=DEFAULT_CONTEXT_DIR,
        help="Thu muc chua cac file summary markdown",
    )
    parser.add_argument(
        "--collection",
        type=str,
        default=DEFAULT_COLLECTION,
        help="Ten collection trong Qdrant",
    )
    parser.add_argument(
        "--qdrant-url",
        type=str,
        default="http://localhost:6333",
        help="URL Qdrant",
    )
    parser.add_argument(
        "--model",
        type=str,
        default=DEFAULT_MODEL_NAME,
        help="Ten model sentence-transformers",
    )
    parser.add_argument(
        "--chunk-size",
        type=int,
        default=900,
        help="So ky tu toi da cho moi chunk",
    )
    parser.add_argument(
        "--chunk-overlap",
        type=int,
        default=120,
        help="So ky tu overlap giua cac chunk",
    )
    parser.add_argument(
        "--batch-size",
        type=int,
        default=128,
        help="So point moi lan upsert",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    ingest_context_to_qdrant(
        context_dir=args.context_dir,
        collection_name=args.collection,
        qdrant_url=args.qdrant_url,
        model_name=args.model,
        chunk_size=args.chunk_size,
        chunk_overlap=args.chunk_overlap,
        batch_size=args.batch_size,
    )


if __name__ == "__main__":
    main()
