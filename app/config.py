from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    DATABASE_URL: str = "sqlite:///app.db"
    CHROMA_DIR: str = "./chromadb"
    UPLOAD_DIR: str = "./uploads"
    LLM_PROVIDER: str = "huggingface"
    OPENAI_API_KEY: str | None = None
    HUGGINGFACE_API_TOKEN: str | None = None
    MAX_DOCS: int = 20
    MAX_PDF_PAGES: int = 1000
    CHUNK_SIZE: int = 1000
    CHUNK_OVERLAP: int = 200
    TOP_K: int = 3

    class Config:
        env_file = ".env"
        extra = "ignore"
