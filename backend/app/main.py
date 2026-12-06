from typing import Any

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile

from app.config import settings
from app.providers import chat_completion, create_reel, generate_speech, require_app_key, transcribe_audio
from app.schemas import ChatRequest, CodeRequest, ReelRequest, SpeechRequest

app = FastAPI(title="Rasa AI API", version="0.1.0", description="Persian-first assistant API for chat, coding, audio, and short-form video.")

CODE_SYSTEM_PROMPT = """You are Rasa, a careful senior software engineering assistant. Help with the user's programming task directly. Inspect supplied context before proposing changes. Provide complete, runnable code when useful; explain assumptions, important edge cases, and how to test the result. Do not claim code was run unless it actually was. Prefer secure defaults and never expose secrets. Answer in Persian unless the user asks for another language."""


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok", "service": "rasa-ai-api"}


@app.get("/v1/capabilities")
async def capabilities() -> dict[str, Any]:
    return {
        "chat": bool(settings.ai_api_key and settings.chat_model),
        "coding": bool(settings.ai_api_key and settings.code_model),
        "speech_generation": bool(settings.ai_api_key and settings.tts_model),
        "audio_transcription": bool(settings.ai_api_key and settings.stt_model),
        "reel_video": bool(settings.video_provider_url),
    }


@app.post("/v1/chat", dependencies=[Depends(require_app_key)])
async def chat(request: ChatRequest) -> dict[str, Any]:
    messages = [message.model_dump() for message in request.messages]
    if not any(message["role"] == "system" for message in messages):
        messages.insert(0, {"role": "system", "content": "You are Rasa, a helpful Persian-first AI assistant. Be clear, useful, and honest about uncertainty. Reply in Persian unless asked otherwise."})
    return await chat_completion(messages, settings.chat_model, request.temperature)


@app.post("/v1/code", dependencies=[Depends(require_app_key)])
async def coding(request: CodeRequest) -> dict[str, Any]:
    user_prompt = f"Programming language: {request.language}\nTask:\n{request.task}"
    if request.context:
        user_prompt += f"\n\nProject context or existing code:\n{request.context}"
    return await chat_completion(
        [{"role": "system", "content": CODE_SYSTEM_PROMPT}, {"role": "user", "content": user_prompt}],
        settings.code_model or settings.chat_model,
        0.2,
    )


@app.post("/v1/audio/speech", dependencies=[Depends(require_app_key)])
async def audio_speech(request: SpeechRequest):
    return await generate_speech(request.input, request.voice, request.format)


@app.post("/v1/audio/transcriptions", dependencies=[Depends(require_app_key)])
async def audio_transcriptions(file: UploadFile = File(...)) -> dict[str, Any]:
    if not file.filename:
        raise HTTPException(status_code=400, detail="A named audio file is required")
    audio = await file.read(25 * 1024 * 1024 + 1)
    if len(audio) > 25 * 1024 * 1024:
        raise HTTPException(status_code=413, detail="Audio file exceeds 25 MB")
    return await transcribe_audio(file.filename, file.content_type or "application/octet-stream", audio)


@app.post("/v1/video/reels", dependencies=[Depends(require_app_key)])
async def video_reels(request: ReelRequest) -> dict[str, Any]:
    payload = request.model_dump()
    return await create_reel(payload)
