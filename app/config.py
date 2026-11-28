"""Settings cargadas desde variables de entorno."""
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

    # Base de datos
    database_url: str = "postgresql+psycopg://wayra:wayra@localhost:5432/wayra"

    # Gemini
    gemini_api_key: str = ""
    gemini_model: str = "gemini-2.0-flash-exp"
    gemini_audio_model: str = "gemini-2.5-flash-preview-native-audio-dialog"

    # Cloud TTS (respaldo silencioso)
    google_application_credentials: str = ""
    tts_voice_name: str = "es-US-Neural2-A"
    tts_language_code: str = "es-US"

    # Almacenamiento
    storage_dir: str = "./data"

    # Modo demo
    demo_mode: bool = False


settings = Settings()
