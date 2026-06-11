from src.exceptions.base import F1StrategyException


class ExtractorException(F1StrategyException):
    error_code = 'EXTRACTOR_ERROR'

class ExtractorNotTrainedException(ExtractorException):
    error_code = 'EXTRACTOR_NOT_TRAINED'