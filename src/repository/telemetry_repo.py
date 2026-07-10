import pandas as pd
from sqlalchemy.orm import sessionmaker
from sqlalchemy import text
from src.exceptions.database import DatabaseConnectionError
from src.database.queries import GET_ONLINE_CONTEXT_QUERY, TEST_TELEMETRY_QUERY, TRAIN_TELEMETRY_QUERY
from src.repository.base import BaseTelemetryRepository



class SQLTelemetryRepository(BaseTelemetryRepository):
    def __init__(self, session_factory: sessionmaker):
        """Внедряем сессию БД извне"""
        self.session_factory = session_factory

    def get_training_data(self) -> pd.DataFrame:
        """Выгружаем тренировочные данные из таблицы train"""
        try: 
            with self.session_factory() as session:
                result = session.execute(text(TRAIN_TELEMETRY_QUERY))
                return pd.DataFrame(result.fetchall(), columns=result.keys())
        except Exception as e:
            raise DatabaseConnectionError(message='Critical error during load of training data:', original_exception=e) from e
    
    def get_test_data(self) -> pd.DataFrame:
        """Выгружаем тестовые данные из таблицы test"""
        try:
            with self.session_factory() as session:
                result = session.execute(text(TEST_TELEMETRY_QUERY))
                return pd.DataFrame(result.fetchall(), columns=result.keys())
        except Exception as e:
            raise DatabaseConnectionError(message='Critical error during load of test data:', original_exception=e) from e
    
    def get_driver_race_history(self, driver: str, race: str, year: int, current_lap: int) -> pd.DataFrame:
        try:
            with self.session_factory() as session:
                bind_params = {
                    'driver': driver,
                    'race': race,
                    'year': year,
                    'current_lap': current_lap
                }
                result = session.execute(text(GET_ONLINE_CONTEXT_QUERY), bind_params)
                return pd.DataFrame(result.fetchall(), columns=result.keys())
        except Exception as e:
            raise DatabaseConnectionError(message="Couldn't load context for driver:", original_exception=e) from e