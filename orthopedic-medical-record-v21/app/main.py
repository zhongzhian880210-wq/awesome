import os
from io import BytesIO
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse, StreamingResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel, Field
from dotenv import load_dotenv
from app.prompts import DISEASES, NOTE_TYPES
from app.services.openai_service import transcribe_audio, generate_note
from app.services.document_service import make_docx

load_dotenv()
app = FastAPI(title="骨科智能语音病历系统 V2.1", version="2.1.0")
app.mount("/static", StaticFiles(directory="app/static"), name="static")

class GenerateRequest(BaseModel):
    disease: str
    note_type: str
    patient: dict = Field(default_factory=dict)
    transcript: str = ""
    exam: str = ""
    tests: str = ""
    treatment: str = ""

class ExportRequest(BaseModel):
    title: str = "骨科病历草稿"
    content: str

@app.get("/", response_class=HTMLResponse)
def home():
    with open("app/static/index.html", "r", encoding="utf-8") as f:
        return f.read()

@app.get("/api/health")
def health():
    return {"status": "ok", "version": "2.1.0", "diseases": DISEASES, "note_types": NOTE_TYPES}

@app.post("/api/transcribe")
async def api_transcribe(audio: UploadFile = File(...)):
    max_mb = int(os.getenv("MAX_AUDIO_MB", "25"))
    raw = await audio.read()
    if not raw:
        raise HTTPException(400, "音频文件为空")
    if len(raw) > max_mb * 1024 * 1024:
        raise HTTPException(413, f"音频超过 {max_mb} MB 限制")
    filename = audio.filename or "recording.webm"
    try:
        text = transcribe_audio(BytesIO(raw), filename)
        return {"transcript": text}
    except Exception as exc:
        raise HTTPException(502, f"语音转写失败：{str(exc)}")

@app.post("/api/generate")
def api_generate(req: GenerateRequest):
    if req.disease not in DISEASES:
        raise HTTPException(400, "请选择支持的病种模板")
    if req.note_type not in NOTE_TYPES:
        raise HTTPException(400, "请选择病历类型")
    if not req.transcript.strip() and not any([req.exam.strip(), req.tests.strip(), req.treatment.strip(), req.patient]):
        raise HTTPException(400, "请先录入或粘贴病历资料")
    try:
        draft = generate_note(req.model_dump())
        return {"draft": draft, "review_required": True}
    except Exception as exc:
        raise HTTPException(502, f"病历生成失败：{str(exc)}")

@app.post("/api/export")
def api_export(req: ExportRequest):
    stream = make_docx(req.title, req.content)
    return StreamingResponse(
        stream,
        media_type="application/vnd.openxmlformats-officedocument.wordprocessingml.document",
        headers={"Content-Disposition": "attachment; filename=orthopedic_note_draft.docx"},
    )
