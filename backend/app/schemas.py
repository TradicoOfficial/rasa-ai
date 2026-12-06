from typing import Literal

from pydantic import BaseModel, Field


class Message(BaseModel):
    role: Literal["system", "user", "assistant"]
    content: str = Field(min_length=1, max_length=100_000)


class ChatRequest(BaseModel):
    messages: list[Message] = Field(min_length=1, max_length=100)
    temperature: float = Field(default=0.4, ge=0, le=2)


class CodeRequest(BaseModel):
    task: str = Field(min_length=1, max_length=50_000)
    language: str = Field(default="auto", max_length=80)
    context: str = Field(default="", max_length=50_000)


class SpeechRequest(BaseModel):
    input: str = Field(min_length=1, max_length=10_000)
    voice: str = Field(default="alloy", max_length=80)
    format: Literal["mp3", "opus", "aac", "flac", "wav", "pcm"] = "mp3"


class ReelRequest(BaseModel):
    prompt: str = Field(min_length=1, max_length=10_000)
    duration_seconds: int = Field(default=30, ge=3, le=60)
    aspect_ratio: Literal["9:16", "16:9", "1:1"] = "9:16"
    style: str = Field(default="cinematic", max_length=120)
