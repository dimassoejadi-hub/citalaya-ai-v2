# Citalaya AI V2 — Integrated Rendering Workspace

## Fitur
- Web workspace dengan upload hingga 4 gambar.
- Reference 01 menjadi primary design/geometry source.
- Reference 02–04 menjadi referensi detail, mood, dan camera/context.
- Prompt builder untuk multi-reference consistency.
- Backend FastAPI untuk OpenAI Images API.
- Hasil render tampil langsung di panel preview.
- Download dan revision flow.

## Jalankan lokal
1. Install Python 3.10+.
2. Ekstrak folder project.
3. Buat virtual environment (opsional tetapi disarankan):
   `python -m venv .venv`
4. Aktifkan environment.
5. Install dependensi:
   `pip install -r requirements.txt`
6. Buat file `.env` di folder project (sejajar dengan `server.py`) dengan isi:
   `OPENAI_API_KEY=sk-...`
   Jangan membagikan file `.env`, mengunggahnya ke chat, atau memasukkannya ke Git. `.env.example` hanya template kosong.
   Alternatif: set `OPENAI_API_KEY` sebagai environment variable di server hosting.
7. Jalankan:
   `python server.py`
8. Buka `http://127.0.0.1:8000`

## Catatan integrasi
- Backend memakai `POST /v1/images/edits` melalui OpenAI Python SDK `client.images.edit`.
- Model default UI: `gpt-image-2.6-sunburst`; opsi `gpt-image-2.6-flare`.
- Nama model dapat perlu disesuaikan dengan akses model yang aktif pada project API Anda.
- API usage ditagihkan terpisah dari langganan ChatGPT.
- Untuk deployment publik: tambahkan autentikasi, rate limiting, validasi MIME/magic bytes, batas ukuran, logging tanpa menyimpan API key, object storage, job queue, dan kebijakan retensi gambar.
- Prototype saat ini mengirim image secara sinkron. Untuk produksi, gunakan job queue/background task dan simpan hasil pada object storage.
- Hasil edit AI tidak menjamin geometri 100% identik; lakukan pemeriksaan visual sebelum digunakan sebagai dokumen teknis.


## Troubleshooting: `Unexpected token '<' ... is not valid JSON`
This means the browser received an HTML page (often a 404/index page) where it expected JSON from `/api/render`. The common cause is opening `static/index.html` directly or deploying only static files without the FastAPI backend.
Always start the backend (`python server.py`) and open `http://127.0.0.1:8000`. The updated frontend now displays this explanation rather than the raw JSON parse error.


## Easiest secure key setup
Run `python setup_key.py`. The script prompts for the API key using a hidden input (the key is not echoed), then writes it locally to `.env`. Do not upload or commit `.env`.


## Deploy online with Render
This project includes `render.yaml` for Render Blueprint deployment.
1. Push the project folder contents to a GitHub repository. Prefer **private** visibility for source code. Do not include `.env` or any secret key.
2. In Render, choose **New > Blueprint**, connect the GitHub repository, and apply the blueprint.
3. When prompted for `OPENAI_API_KEY`, paste the secret key into Render's environment-variable prompt. It is stored server-side; never commit it.
4. Render builds with `pip install -r requirements.txt` and starts `uvicorn server:app --host 0.0.0.0 --port $PORT`.
5. Open the generated `https://<service-name>.onrender.com` URL.
6. Verify `https://<service-name>.onrender.com/api/health` returns `ok: true` and `api_key_configured: true`.

The blueprint uses Render's free plan for initial deployment. Free web services spin down after 15 minutes idle and can take about a minute to wake. Upgrade to an always-on paid instance only after approving the hosting cost. Image generation usage is billed separately by OpenAI.


## Build validation notes (V2.1)
- FastAPI app initialization and static asset paths are corrected.
- `.env` is excluded by `.gitignore`; configure `OPENAI_API_KEY` as a Render secret.
- GPT Image 2.6 Sunburst/Flare are used for image edits. Access may depend on API project eligibility and billing.
- Run `python -m py_compile server.py setup_key.py` to check Python syntax before deployment.


## Build validation notes (V2.1)
- FastAPI app initialization and static asset paths are corrected.
- `.env` is excluded by `.gitignore`; configure `OPENAI_API_KEY` as a Render secret.
- GPT Image 2.6 Sunburst/Flare are used for image edits; API project eligibility and billing may apply.
- Run `python -m py_compile server.py setup_key.py` before deployment.
