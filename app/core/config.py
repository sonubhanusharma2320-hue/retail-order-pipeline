from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    APP_NAME: str = "Retail Order Pipeline"
    RABBITMQ_HOST: str = "localhost"
    RABBITMQ_PORT: int = 5672
    RABBITMQ_USER: str = "retail"
    RABBITMQ_PASSWORD: str = "retail123"


settings = Settings()