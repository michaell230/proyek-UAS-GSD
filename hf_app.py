"""Hugging Face Spaces entrypoint (free Gradio SDK) serving the custom FastAPI UI at /."""

import os
import uvicorn
from app.main import app

try:
    import gradio as gr
except ImportError:
    gr = None

if gr is not None:
    with gr.Blocks(title="FMIPA UNESA — Sistem Rekomendasi Dospem") as _gradio_helper:
        gr.Markdown(
            "## Antarmuka Utama Tersedia di Halaman Depan (`/`)\n"
            "Buka [Halaman Utama Sistem Rekomendasi Dosen Pembimbing](/)."
        )
    app = gr.mount_gradio_app(app, _gradio_helper, path="/gradio")


if __name__ == "__main__":
    port = int(os.environ.get("PORT", "7860"))
    print(f"Starting FastAPI+Gradio on port {port} (GRADIO_SERVER_PORT={os.environ.get('GRADIO_SERVER_PORT')})")
    uvicorn.run(app, host="0.0.0.0", port=port, workers=1)
