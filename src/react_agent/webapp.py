"""Custom Starlette app that serves static frontend and data files.

Mounted via langgraph.json  →  http.app = "./src/react_agent/webapp.py:app"
"""

from pathlib import Path

from starlette.applications import Starlette
from starlette.routing import Mount
from starlette.staticfiles import StaticFiles

_ROOT = Path(__file__).resolve().parent.parent.parent

app = Starlette(
    routes=[
        # Serve chatbot UI:  /static/chatbot.html
        Mount("/static", StaticFiles(directory=str(_ROOT / "static"), html=True)),
        # Serve GLB 3D models:  /data_vf/models/vinfast_vf9.glb
        Mount("/data_vf", StaticFiles(directory=str(_ROOT / "data_vf"))),
    ],
)
