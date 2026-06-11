import pandas as pd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from src.database.queries import get_fe_telemetry_query
from src.repository.base import BaseTelemetryRepository



class SQLTelemetryRepository(BaseTelemetryRepository):
    def __init__(self, session_factory: sessionmaker):
        """Внедряем сессию БД извне"""
        self.session_factory = session_factory

    def get_training_data(self) -> pd.DataFrame:
        """Выгружаем тренировочные данные из таблицы train"""
        query = get_fe_telemetry_query(is_train=True, table_name='train_telemetry')     
        with self.session_factory() as session:
            result = session.execute(text(query))
            return pd.DataFrame(result.fetchall(), columns=result.keys()) 
    
    def get_test_data(self) -> pd.DataFrame:
        """Выгружаем тестовые данные из таблицы test"""
        query = get_fe_telemetry_query(is_train=False, table_name='test_telemetry')     
        with self.session_factory() as session:
            result = session.execute(text(query))
            return pd.DataFrame(result.fetchall(), columns=result.keys())