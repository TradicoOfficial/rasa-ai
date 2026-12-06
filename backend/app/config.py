from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", env_file_encoding="utf-8", extra="ignore")

    ai_api_key: str = ""
    ai_base_url: str = "https://api.openai.com/v1"
    chat_model: str = ""
    code_model: str = ""
    tts_model: str = ""
    stt_model: str = ""
    video_provider_url: str = ""
    video_provider_api_key: str = ""
    app_api_key: str = ""


settings = Settings()
