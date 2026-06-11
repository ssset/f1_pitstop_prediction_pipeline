import pandas as pd
from sqlalchemy import Engine
from sqlalchemy.orm import sessionmaker
from src.config import Settings
from sqlalchemy.exc import OperationalError, ProgrammingError
from src.database.connection import Base
from src.database.models import TestTelemetryORM, TrainTelemetryORM
from src.database.utils import sanitize_column_name
from src.exceptions import DatabaseConnectionError
from src.exceptions.base import F1StrategyException
from src.exceptions.database import EmptyDatasetError
from src.ioc import container


def init_database(engine: Engine, session_factory: sessionmaker, app_settings: Settings):
    try:
        Base.metadata.drop_all(bind=engine)
        Base.metadata.create_all(bind=engine)
    except (OperationalError, ProgrammingError) as db_err:
        raise DatabaseConnectionError(
            message='Could not recreate db structure',
            original_exception=db_err
        )
    
    session = session_factory()
    try:
        data_flow = [
            ('Train', app_settings.TRAIN_DATA_PATH, TrainTelemetryORM.__tablename__),
            ('Test', app_settings.TEST_DATA_PATH, TestTelemetryORM.__tablename__)
        ]

        for mode, file_path, table_name in data_flow:
            df = pd.read_csv(file_path)
            if df.empty:
                raise EmptyDatasetError(message=f'File was not found in {file_path}')
            df.columns = [sanitize_column_name(c) for c in df]
            df.to_sql(table_name, con=engine, if_exists='append', index=False)

    except F1StrategyException as e:
        raise DatabaseConnectionError(message='Error in initializing database',
                                      original_exception=e)
    finally:
        session.close()

if __name__ == '__main__':
    resolved_engine = container.resolve(Engine)
    resolved_session_factory = container.resolve(sessionmaker)
    resolved_settings = container.resolve(Settings)

    try:
        init_database(
            engine=resolved_engine,
            session_factory=resolved_session_factory,
            app_settings=resolved_settings
        )
    except Exception as unexpected_err:
        raise DatabaseConnectionError(
            message='Error during initializing database!',
            original_exception=unexpected_err
        )