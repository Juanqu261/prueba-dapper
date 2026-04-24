import os
import json
from typing import Optional, Dict
from pydantic import BaseModel, Field
from pydantic_settings import BaseSettings

class ScrapingRules(BaseModel):
    url_base: str
    entity_value: str
    fixed_classification_id: int
    default_rtype_id: int
    classification_keywords: dict[str, int]
    request_timeout_seconds: int
    default_num_pages_to_scrape: int
    num_pages_to_check_for_new_content: int

class FieldValidation(BaseModel):
    type: str
    required: bool
    regex: Optional[str] = None

class ValidationRules(BaseModel):
    max_title_length: int
    fields: Dict[str, FieldValidation] = Field(default_factory=dict)

class RulesConfig(BaseModel):
    scraping: ScrapingRules
    validations: ValidationRules

def load_rules() -> RulesConfig:
    base_dir = os.path.dirname(__file__)
    rules_path = os.path.join(base_dir, "rules.json")
    with open(rules_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
    return RulesConfig(**data)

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
    
    rules: RulesConfig = load_rules()

    class Config:
        env_file = ".env"
        env_file_encoding = "utf-8"
        extra = "ignore"

settings = Settings()
