import hmac
from typing import Any

import httpx
from fastapi import Header, HTTPException, status
from fastapi.responses import Response

from app.config import settings


async def require_app_key(authorization: str | None = Header(default=None)) -> None:
    # Convenient for local development; set APP_API_KEY before exposing the service.
    if not settings.app_api_key:
        return
    supplied = authorization.removeprefix("Bearer ") if authorization else ""
    if not hmac.compare_digest(supplied, settings.app_api_key):
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid or missing API key")


async def chat_completion(messages: list[dict[str, str]], model: str, temperature: float) -> dict[str, Any]:
    if not settings.ai_api_key or not model:
        raise HTTPException(status_code=503, detail="AI provider is not configured")
    url = f"{settings.ai_base_url.rstrip('/')}/chat/completions"
    try:
        async with httpx.AsyncClient(timeout=90) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={"model": model, "messages": messages, "temperature": temperature},
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="AI provider rejected the request") from exc
    except (httpx.RequestError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not reach AI provider") from exc


async def generate_speech(text: str, voice: str, output_format: str) -> Response:
    if not settings.ai_api_key or not settings.tts_model:
        raise HTTPException(status_code=503, detail="Speech provider is not configured")
    url = f"{settings.ai_base_url.rstrip('/')}/audio/speech"
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                json={"model": settings.tts_model, "input": text, "voice": voice, "response_format": output_format},
            )
            response.raise_for_status()
            return Response(content=response.content, media_type=response.headers.get("content-type", "audio/mpeg"))
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="Speech provider rejected the request") from exc
    except httpx.RequestError as exc:
        raise HTTPException(status_code=502, detail="Could not reach speech provider") from exc


async def transcribe_audio(filename: str, content_type: str, audio: bytes) -> dict[str, Any]:
    if not settings.ai_api_key or not settings.stt_model:
        raise HTTPException(status_code=503, detail="Transcription provider is not configured")
    url = f"{settings.ai_base_url.rstrip('/')}/audio/transcriptions"
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(
                url,
                headers={"Authorization": f"Bearer {settings.ai_api_key}"},
                data={"model": settings.stt_model},
                files={"file": (filename, audio, content_type)},
            )
            response.raise_for_status()
            return response.json()
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="Transcription provider rejected the request") from exc
    except (httpx.RequestError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not reach transcription provider") from exc


async def create_reel(payload: dict[str, Any]) -> dict[str, Any]:
    if not settings.video_provider_url:
        raise HTTPException(status_code=503, detail="Video provider is not configured")
    headers = {}
    if settings.video_provider_api_key:
        headers["Authorization"] = f"Bearer {settings.video_provider_api_key}"
    try:
        async with httpx.AsyncClient(timeout=180) as client:
            response = await client.post(settings.video_provider_url, headers=headers, json=payload)
            response.raise_for_status()
            result = response.json()
            if not isinstance(result, dict):
                raise HTTPException(status_code=502, detail="Video provider returned an invalid response")
            return result
    except httpx.HTTPStatusError as exc:
        raise HTTPException(status_code=502, detail="Video provider rejected the request") from exc
    except (httpx.RequestError, ValueError) as exc:
        raise HTTPException(status_code=502, detail="Could not reach video provider") from exc
