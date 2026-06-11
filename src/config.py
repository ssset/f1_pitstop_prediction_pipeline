from pathlib import Path
from pydantic import field_validator, ValidationError
from pydantic_settings import BaseSettings, SettingsConfigDict

from src.exceptions.validation import EnviromentConfigError, FileNotFoundError


class Settings(BaseSettings):
    BASE_DIR: Path = Path(__file__).resolve().parent.parent
    DATABASE_URL: str
    CATBOOST_PARAMS_PATH: Path
    PREDICTIONS_OUTPUT_PATH: Path
    TRAIN_DATA_PATH: Path
    TEST_DATA_PATH: Path
    CAT_FEATURES: list['str']

    model_config = SettingsConfigDict(
        env_file='.env',
        env_file_encoding='utf-8',
        extra='ignore'
    )

    @field_validator('CATBOOST_PARAMS_PATH', "TRAIN_DATA_PATH", "TEST_DATA_PATH")
    @classmethod
    def validate_config_exists(cls, value: Path) -> Path:
        if not value.is_absolute():
            root = Path(__file__).resolve().parent.parent
            full_path = root / value
        else:
            full_path = value
    
        if not full_path.exists():
            raise FileNotFoundError(f'File not found in {full_path}')
    
        return full_path

    @field_validator('CAT_FEATURES', mode='before')
    @classmethod
    def parse_cat_features(cls, value: str) -> list[str]:
        if isinstance(value, str):
            return [item.strip().lower() for item in value.split(',') if item.strip()]
        return value

try:
    settings = Settings()
except ValidationError as pydantic_err:
    raise EnviromentConfigError(
        message='Critical error in env initializing. Check the .env file.',
        original_exception=pydantic_err
    )