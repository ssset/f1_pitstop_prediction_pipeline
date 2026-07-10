import logging
import re
from dataclasses import dataclass
from sqlalchemy import text

import pandas as pd
from sqlalchemy.orm import Session, sessionmaker

from src.config import Settings
from src.database.models import TestTelemetryORM, TrainTelemetryORM
from src.exceptions.data import DataExtractionError, DataFormationError, DataLoadError
from src.ioc import init_container



logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

@dataclass
class F1DataIngester:
    session_factory: sessionmaker

    @staticmethod
    def _to_snake_case(name: str) -> str:
        name = name.replace(' (s)', '_s').replace('(s)', '_s')
        name =  name.replace(' (text)', '').replace(' (id)', 'id')
        s1 = re.sub('(.)([A-Z][a-z]+)', r'\1_\2', name)
        s2 = re.sub('([a-z0-9])([A-Z])', r'\1_\2', s1).lower()
        s3 =  re.sub(r'[^a-z0-9_]', '', s2.replace(' ', '_'))

        return re.sub(r'_+', '_', s3)

    def extract(self, file_path: str) -> pd.DataFrame:
        logger.info(f'Extracting data from {file_path}...')
        try:
            return pd.read_csv(file_path)
        except Exception as e:
            raise DataExtractionError(message='Error during data extracting:', original_exception=e) from e


    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        logger.info('Transforming data...')
        try:
            if 'id' not in df.columns:
                raise KeyError('Data file requires "id" table!')
            df.columns = [self._to_snake_case(col) for col in df.columns]

            int_columns = [
                'pit_next_lap', 'id', 'year', 'stint',
                           'position', 'lap_number', 'pit_stop', 
                           ]
            num_cols = df.select_dtypes(include='number').columns.to_list()

            for col in num_cols:
                df[col] = df[col].fillna(0)
            
            for col in int_columns:
                if col in df.columns:
                    df[col] = df[col].astype(int)
            
            return df.dropna(subset=['id'])
        except Exception as e:
            raise DataFormationError(message='Error during data transform. Check the tables.', original_exception=e) from e


    def _truncate_table(self, session: Session, model_class):
        table_name = model_class.__table__.name
        session.execute(text(f'TRUNCATE TABLE {table_name} RESTART IDENTITY CASCADE;'))
        session.flush()

    def load(self, df: pd.DataFrame, table_name: str, model_class) -> None:
        logger.info(f'Loading data into table {table_name}...')

        with self.session_factory() as session:
            try:
                self._truncate_table(session=session, model_class=model_class)
                records = df.to_dict(orient='records')
                session.bulk_insert_mappings(model_class, records)
                session.commit()

                logger.info(f'Successfully loaded {len(records)} records')
            except Exception as e:
                session.rollback()
                raise DataLoadError(message=f'Error during loading data in SQLAlchemy model: {model_class}', original_exception=e) from e
    
    def run_pipeline(self, file_path: str, model_class) -> None:
        raw_data = self.extract(file_path=file_path)
        transformed_data = self.transform(df=raw_data)
        self.load(df=transformed_data, table_name=model_class.__table__.name,model_class=model_class)


if __name__ == "__main__":
    try:
        container = init_container()
        factory = container.resolve(sessionmaker)
        settings = container.resolve(Settings)
        ingester = F1DataIngester(session_factory=factory)
        logger.info(f'Обработка train датасета из {settings.TRAIN_DATA_PATH}')
        ingester.run_pipeline(
            file_path=settings.TRAIN_DATA_PATH,
            model_class=TrainTelemetryORM
        )
        logger.info(f'Обработка test датасета из {settings.TEST_DATA_PATH}')
        ingester.run_pipeline(
            file_path=settings.TEST_DATA_PATH,
            model_class=TestTelemetryORM
        )
        logger.info('Все таблицы успешно инициализированны')
    except Exception as e:
        logger.critical(f'Critical error during ingester process: {e}')
        exit(1)