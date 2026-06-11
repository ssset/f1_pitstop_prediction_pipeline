import json
import os
from pathlib import Path
import pandas as pd
from catboost import CatBoostClassifier, Pool
from src.config import Settings
from src.exceptions import DatabaseConnectionError, ModelConfigurationError, ModelNotTrainedError
from src.repository.base import BaseTelemetryRepository
from src.features.base import BaseFeatureExtractor

class F1ModelPipeline:
    def __init__ (
            self,
            repository: BaseTelemetryRepository,
            extractor: BaseFeatureExtractor,
            app_settings: Settings,
    ):
        """
        Внедряем зависимости извне.
        Класс зависит от абстрактного интерфейса репазитория и экстрактора фич.
        """
        self.repository = repository
        self.feature_extractor = extractor
        self.settings = app_settings
        self.model = None

        self.hyperparams = self._load_hyperparams(self.settings.CATBOOST_PARAMS_PATH)
    
    def _load_hyperparams(self, config_path: Path) -> dict:
        """Private метод для безопасного чтения конфига гиперпараметров."""
        if not os.path.exists(config_path):
            raise ModelConfigurationError(f'Configuration file with hyperparams was not found in {config_path}')
        try:
            with open(config_path, 'r', encoding='utf-8') as f:
                return json.load(f)
        except json.JSONDecodeError as csv_err:
            raise ModelConfigurationError(
                message='Could not parse conf file.',
                original_exception=csv_err
            )

    def run_training(self):
        """Полный цикл загрузки данных и обучения модели"""
        raw_train_df = self.repository.get_training_data()

        if raw_train_df.empty:
            raise DatabaseConnectionError('Train table in database is empty.')

        X, y, _ =  self.feature_extractor.transform(raw_train_df, is_train=True)
        model_params = {
            **self.hyperparams,
            "loss_function": "Logloss",
            "task_type": "CPU",
            "border_count": 254,
            "verbose": 100,
            "gpu_cat_features_storage":"CpuPinnedMemory"
        }        

        self.model = CatBoostClassifier(**model_params)

        train_pool = Pool(X, y, cat_features=self.feature_extractor.cat_features)
        self.model.fit(train_pool)
    
    def run_inference(self) -> pd.DataFrame:
        """Цикл предсказаний на новых, тестовых данных"""
        if self.model is None:
            raise ModelNotTrainedError('Trying to make a prediction on an untrained model!')
        
        raw_test_df = self.repository.get_test_data()
        if raw_test_df.empty:
            raise DatabaseConnectionError('Test table in database is empty.')
        
        X_test, _, _ = self.feature_extractor.transform(raw_test_df, is_train=False)
        test_pool = Pool(X_test, cat_features=self.feature_extractor.cat_features)
        prob = self.model.predict_proba(test_pool)[:,1]

        submit_df = pd.DataFrame({
            'id': raw_test_df['id'].reset_index(drop=True),
            'PitNextLap': prob
        })

        return submit_df