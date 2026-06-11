from src.exceptions.base import F1StrategyException


class ValidationException(F1StrategyException):
    error_code = 'VALIDATION_ERROR'

class EnviromentConfigError(ValidationException):
    error_code = 'ENV_CONFIG_INVALID'

class FileNotFoundError(ValidationException):
    error_code = 'CONFIG_FILE_NOT_FOUND'