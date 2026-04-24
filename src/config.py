import os
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    # Variables generales
    is_local: bool = False
    
    # Variables AWS Secrets
    secret_name: str = "Test"
    aws_region: str = "us-east-1"
    
    # Variables de base de datos local (solo se usan si is_local=True)
    db_name: str = "airflow"
    db_username: str = "airflow"
    db_password: str = "airflow"
    db_host: str = "postgres"
    db_port: int = 5432

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
