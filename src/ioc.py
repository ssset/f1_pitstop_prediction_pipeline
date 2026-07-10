import punq
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker

from src.config import Settings, settings
from src.database.connection import create_db_engine, create_session_factory
from src.features.base import BaseFeatureExtractor
from src.repository.base import BaseTelemetryRepository
from src.repository.telemetry_repo import SQLTelemetryRepository
from src.features.extractor import F1FeatureExtractor
from src.pipeline.model_pipeline import F1ModelPipeline


def init_container() -> punq.Container:
   return _init_container()

def _init_container() -> punq.Container:
    container = punq.Container()
    
    container.register(Settings, instance=settings)
    container.register(Engine, factory=lambda: create_db_engine(settings.DATABASE_URL), scope=punq.Scope.singleton)
    container.register(sessionmaker, factory=lambda: create_session_factory(container.resolve(Engine)), scope=punq.Scope.singleton)
    container.register(BaseTelemetryRepository, SQLTelemetryRepository)
    container.register(BaseFeatureExtractor, factory=lambda: F1FeatureExtractor(cat_features=settings.CAT_FEATURES), scope=punq.Scope.singleton)
    container.register(F1ModelPipeline, scope=punq.Scope.singleton)

    return container
