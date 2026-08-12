from pydantic_settings import BaseSettings


class Settings(BaseSettings):
    # MySQL
    mysql_host: str = "mysql"
    mysql_port: int = 3306
    mysql_user: str = "shop_user"
    mysql_password: str = "shop_password"
    mysql_db: str = "shopping_db"

    # Redis
    redis_host: str = "redis"
    redis_port: int = 6379

    # Auth
    jwt_secret: str = "CHANGE_ME_SUPER_SECRET_KEY"
    jwt_algorithm: str = "HS256"
    jwt_expire_minutes: int = 60 * 24  # 24h

    # OpenAI (Chat Assistant)
    openai_api_key: str = ""
    openai_model: str = "gpt-4o-mini"

    # Business rules
    max_chat_prompts_per_session: int = 5
    chat_session_ttl_seconds: int = 60 * 60 * 6  # 6h "session"

    class Config:
        env_file = ".env"

    @property
    def database_url(self) -> str:
        return (
            f"mysql+pymysql://{self.mysql_user}:{self.mysql_password}"
            f"@{self.mysql_host}:{self.mysql_port}/{self.mysql_db}"
        )


settings = Settings()
