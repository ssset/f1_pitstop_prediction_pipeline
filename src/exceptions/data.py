from src.exceptions.base import F1StrategyException


class DataError(F1StrategyException):
    error_code = 'DATA_ERR'


class DataExtractionError(DataError):
    error_code = 'ERROR_DURING_EXTRACTION_FROM_CSV'


class DataFormationError(DataError):
    error_code = 'ERROR_DURING_DATA_TRANSFORM'


class DataLoadError(DataError):
    error_code = 'ERR_DURING_LOAD'