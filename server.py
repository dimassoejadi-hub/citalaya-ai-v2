import base64
import os
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, File, Form, HTTPException, UploadFile
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from dotenv import load_dotenv
from openai import OpenAI

BASE_DIR = Path(__file__).resolve().parent
load_dotenv(BASE_DIR / ".env")  # Secret stays server-side.

app = FastAPI(title="Citalaya AI V2", version="2.0.1")
app.mount("/static", StaticFiles(directory=str(BASE_DIR / "static")), name="static")

@app.get("/")
def home():
    return FileResponse(BASE_DIR / "static" / "index.html")

@app.get("/api/health")
def health():
    return {"ok": True, "api_key_configured": bool(os.getenv("OPENAI_API_KEY"))}

@app.post("/api/render")
async def render(
    prompt: str = Form(...),
    model: str = Form("gpt-image-2.6-sunburst"),
    quality: str = Form("high"),
    agent: str = Form("Exterior Render"),
    revision: bool = Form(False),
    primary_image: UploadFile = File(...),
    reference_images: Optional[List[UploadFile]] = File(None),
):
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise HTTPException(status_code=503, detail="OPENAI_API_KEY belum dikonfigurasi di environment server.")
    allowed_models = {"gpt-image-2.6-sunburst", "gpt-image-2.6-flare"}
    if model not in allowed_models:
        raise HTTPException(status_code=400, detail="Model tidak diizinkan.")
    if quality not in {"low", "medium", "high", "auto"}:
        raise HTTPException(status_code=400, detail="Quality tidak valid.")

    uploads = [primary_image] + (reference_images or [])
    if len(uploads) > 4:
        raise HTTPException(status_code=400, detail="Maksimal 4 gambar referensi.")
    image_files = []
    for item in uploads:
        content = await item.read()
        if len(content) > 20 * 1024 * 1024:
            raise HTTPException(status_code=413, detail=f"{item.filename}: ukuran maksimum 20 MB.")
        if item.content_type not in {"image/png", "image/jpeg", "image/webp"}:
            raise HTTPException(status_code=415, detail=f"{item.filename}: format harus PNG, JPEG, atau WEBP.")
        # SDK accepts file-like objects; BytesIO keeps upload in memory.
        from io import BytesIO
        stream = BytesIO(content)
        stream.name = item.filename or "reference.png"
        image_files.append(stream)

    try:
        client = OpenAI(api_key=api_key)
        response = client.images.edit(
            model=model,
            image=image_files,
            prompt=prompt,
            quality=quality,
            size="auto",
            output_format="png",
        )
        encoded = response.data[0].b64_json
        if not encoded:
            raise RuntimeError("Image API tidak mengembalikan b64_json.")
        return {
            "image": encoded,
            "mime_type": "image/png",
            "model": model,
            "quality": quality,
            "agent": agent,
        }
    except Exception as exc:
        # Avoid returning secrets or request headers to the browser.
        raise HTTPException(status_code=502, detail="Permintaan OpenAI Image API gagal. Periksa konfigurasi model, billing, dan log server.")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("server:app", host="127.0.0.1", port=8000, reload=True)
