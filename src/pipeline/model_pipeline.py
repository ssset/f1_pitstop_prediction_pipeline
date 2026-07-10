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
    
    def save_model(self, model_path: Path | str, extractor_path: Path | str) -> None:
        if self.model is None: 
            raise ModelConfigurationError('Cannot save an untrained model!')
        self.model.save_model(str(model_path))
        self.feature_extractor.save_state(extractor_path)
    
    def load_model(self, model_path: Path | str, extractor_path: Path | str) -> None:
        self.model = CatBoostClassifier()
        self.model.load_model(str(model_path))
        self.feature_extractor.load_state(extractor_path)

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
        self.save_model(model_path=self.settings.MODEL_DUMP_PATH, extractor_path=self.settings.EXTRACTOR_STATE_PATH)
    
    def predict_online(self, current_lap_data: dict) -> float:
        if self.model is None:
            raise ModelNotTrainedError('Cannot predict data with untained model!')
        
        history_df = self.repository.get_driver_race_history(
            driver=current_lap_data['driver'],
            race=current_lap_data['race'],
            year=int(current_lap_data['year']),
            current_lap=int(current_lap_data['current_lap'])
        )

        current_df = pd.DataFrame([current_lap_data])
        current_df['group_id'] = f"{current_lap_data['race']}_{current_lap_data['year']}"
        if 'lap_time_s' in current_df.columns:
            current_df = current_df.rename(columns={'lap_time_s': 'lap_time'})
        
        combined_df = pd.concat([history_df, current_df], ignore_index=True)

        last_idx = combined_df.index[-1]
        if len(combined_df) > 1:
            prev_idx = combined_df.index[-2]
            combined_df.loc[last_idx, 'pitstop_previous_lag'] = combined_df.loc[prev_idx, 'pit_stop']
            combined_df.loc[last_idx, 'laptime_self_lag'] = combined_df.loc[last_idx, 'lap_time'] - combined_df.loc[prev_idx, 'lap_time']
        else:
            combined_df.loc[last_idx, 'pitstop_previous_lag'] = 0
            combined_df.loc[last_idx, 'laptime_self_lag'] = 0
        
        X_processed, _, _ = self.feature_extractor.transform(combined_df, is_train=False)
        X_live = X_processed.iloc[[-1]]
        live_pool = Pool(X_live, cat_features=self.feature_extractor.cat_features)
        probability = self.model.predict_proba(live_pool)[0, 1]

        return float(probability)