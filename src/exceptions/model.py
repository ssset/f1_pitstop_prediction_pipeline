from src.exceptions.base import F1StrategyException


class ModelException(F1StrategyException):
    error_code = 'MODEL_ERROR'

class ModelConfigurationError(ModelException):
    error_code = 'MODEL_PARAMS_INVALID'

class ModelNotTrainedError(ModelException):
    error_code = 'MODEL_NOT_TRAINED'