from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    ollama_base_url: str = "http://localhost:11434"
    ollama_model: str = "llama3.1"
    app_port: int = 8080

    class Config:
        env_file = ".env"


settings = Settings()
