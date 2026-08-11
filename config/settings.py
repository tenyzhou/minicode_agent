import os
from dotenv import load_dotenv

load_dotenv()

class Settings:
    API_KEY: str = os.getenv("OPENAI_API_KEY", "")
    BASE_URL: str = os.getenv("OPENAI_BASE_URL", "https://api.deepseek.com")
    MODEL_NAME: str = os.getenv("MODEL_NAME", "deepseek-chat")
    MAX_TURNS: int = 10
    MAX_TOOL_OUTPUT_LENGTH: int = 800

settings = Settings()
