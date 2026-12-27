import os
from openai import OpenAI
from app.prompts import SYSTEM_PROMPT, build_user_prompt

def _client() -> OpenAI:
    key = os.getenv("OPENAI_API_KEY", "").strip()
    if not key or key.startswith("replace_"):
        raise RuntimeError("服务端尚未配置 OPENAI_API_KEY")
    return OpenAI(api_key=key)

def transcribe_audio(file_obj, filename: str) -> str:
    # OpenAI 官方当前文件转写推荐模型为 gpt-transcribe。
    model = os.getenv("OPENAI_TRANSCRIBE_MODEL", "gpt-transcribe")
    result = _client().audio.transcriptions.create(
        model=model,
        file=(filename, file_obj),
        response_format="text",
    )
    return str(result).strip()

def generate_note(data: dict) -> str:
    model = os.getenv("OPENAI_MODEL", "gpt-6.3-astra")
    response = _client().responses.create(
        model=model,
        instructions=SYSTEM_PROMPT,
        input=build_user_prompt(data),
    )
    text = getattr(response, "output_text", "") or ""
    if not text.strip():
        raise RuntimeError("模型未返回可用文本，请重试或检查模型配置")
    return text.strip()
