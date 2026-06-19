from pydantic_settings import BaseSettings, SettingsConfigDict

class Settings(BaseSettings):
    DATABASE_URL:str
    REDIS_URL:str
    GROQ_API_KEY:str
    LANGCHAIN_TRACING_V2:str
    LANGCHAIN_API_KEY:str
    LANGCHAIN_PROJECT:str
    SECRET_KEY:str
    REFRESH_SECRET_KEY:str
    ALGORITHM:str
    ACCESS_TOKEN_EXPIRE_MINUTES:int
    REFRESH_TOKEN_EXPIRE_DAYS:int
    model_config = SettingsConfigDict(env_file=".env", extra="ignore")

settings = Settings()