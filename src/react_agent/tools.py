from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Callable, Dict, List, Optional

import httpx
from langchain_core.tools import tool

from react_agent.rag import (
    list_vinfast_models,
    query_vinfast_json,
    query_vinfast_rag_async,
)

_REPO_ROOT = Path(__file__).parent.parent.parent
MODELS_DIR = _REPO_ROOT / "data_vf" / "models"

_VINFAST_GLB_MAP: Dict[str, str] = {
    "vf 3": "vinfast_vf3.glb",
    "vf3": "vinfast_vf3.glb",
    "vf 9": "vinfast_vf9.glb",
    "vf9": "vinfast_vf9.glb",
    "lux a2": "vinfast_lux.glb",
    "lux sa2": "vinfast_lux.glb",
    "lux": "vinfast_lux.glb",
}

NHTSA_MODELS_URL = "https://vpic.nhtsa.dot.gov/api/vehicles/getmodelsformake/{make}?format=json"


def _is_vinfast_query(query: str) -> bool:
    q = query.lower()
    return "vinfast" in q or "vf 3" in q or "vf 9" in q or "vf3" in q or "vf9" in q or "lux a2" in q or "lux sa2" in q


@tool
async def get_car_specs(query: str) -> str:
    """Look up car specifications. For VinFast models uses local RAG; for other makes queries the NHTSA API."""
    if _is_vinfast_query(query):
        exact = query_vinfast_json(query)
        if exact:
            return (
                f"**{exact['name']}** ({exact['segment']} – {exact['engine_type']})\n\n"
                + "\n".join(f"- **{k}**: {v}" for k, v in exact["specs"].items())
            )
        rag_result = await query_vinfast_rag_async(query, k=4)
        if rag_result.strip():
            return f"VinFast RAG search results for: *{query}*\n\n{rag_result}"
        return (
            f"Không tìm thấy thông tin cho '{query}'. "
            f"Các mẫu xe VinFast hiện có: {', '.join(list_vinfast_models())}."
        )

    # NHTSA
    parts = query.split()
    make = parts[0] if parts else "unknown"
    model_hint = parts[1] if len(parts) > 1 else ""
    year_hint = next((p for p in parts if p.isdigit() and len(p) == 4), "")

    try:
        async with httpx.AsyncClient(timeout=15) as client:
            url = NHTSA_MODELS_URL.format(make=make)
            resp = await client.get(url)
            resp.raise_for_status()
            data = resp.json()
            results = data.get("Results", [])

        if not results:
            return f"NHTSA did not return any models for make '{make}'. Try a different query."

        if model_hint:
            filtered = [
                r for r in results
                if model_hint.lower() in r.get("Model_Name", "").lower()
            ]
            results = filtered or results

        lines = [f"🔍 NHTSA results for **{make}** ({len(results)} models found):"]
        for r in results[:10]:
            lines.append(f"- {r.get('Make_Name', make)} {r.get('Model_Name', '')}")

        if year_hint:
            lines.append(
                f"\n💡 For detailed safety ratings, visit: "
                f"https://api.nhtsa.gov/SafetyRatings/modelyear/{year_hint}/make/{make}"
            )
        return "\n".join(lines)

    except Exception as exc:  # noqa: BLE001
        return f"⚠️ NHTSA API error: {exc}. Please check the make/model name and try again."


@tool
def load_3d_model(model_name: str) -> str:
    """Load a 3D GLB model for a VinFast car. Returns JSON with the GLB path and viewer URL."""
    needle = model_name.lower().strip()

    glb_filename: Optional[str] = None
    for key, filename in _VINFAST_GLB_MAP.items():
        if key in needle:
            glb_filename = filename
            break

    if glb_filename is None:
        return json.dumps(
            {
                "available": False,
                "error": (
                    f"No 3D model found for '{model_name}'. "
                    "Available models: VinFast VF 3, VinFast VF 9, VinFast Lux."
                ),
            },
            ensure_ascii=False,
        )

    glb_path = MODELS_DIR / glb_filename
    viewer_slug = glb_filename.replace(".glb", "")
    viewer_url = f"/static/index.html?model={viewer_slug}"

    return json.dumps(
        {
            "available": True,
            "model_name": model_name,
            "glb_filename": glb_filename,
            "glb_path": str(glb_path),
            "viewer_url": viewer_url,
            "instructions": (
                f"Open {viewer_url} in a browser to view the interactive 3D model. "
                f"The Three.js viewer will load {glb_filename} automatically."
            ),
        },
        ensure_ascii=False,
        indent=2,
    )


def _sync_ddg_search(query: str, max_results: int = 5) -> List[Dict[str, Any]]:
    from duckduckgo_search import DDGS

    results: List[Dict[str, Any]] = []
    with DDGS() as ddgs:
        for r in ddgs.text(query, max_results=max_results):
            results.append(r)
    return results


@tool
async def search_review(query: str) -> str:
    """Search the web for car reviews and articles using DuckDuckGo."""
    import asyncio

    try:
        results = await asyncio.to_thread(_sync_ddg_search, query, 5)

        if not results:
            return f"No review results found for: '{query}'."

        lines = [f"Review search results for: *{query}*\n"]
        for i, r in enumerate(results, 1):
            title = r.get("title", "N/A")
            href = r.get("href", "")
            body = r.get("body", "")
            lines.append(f"**{i}. {title}**\n{href}\n{body}\n")
        return "\n".join(lines)

    except Exception as exc:  # noqa: BLE001
        return f"DuckDuckGo search error: {exc}"

TOOLS: List[Callable[..., Any]] = [get_car_specs, load_3d_model, search_review]
