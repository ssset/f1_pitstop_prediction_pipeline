from src.exceptions.base import F1StrategyException


class DatabaseException(F1StrategyException):
    error_code = "DATABASE:ERROR" 


class DatabaseConnectionError(DatabaseException):
    error_code = 'DB_CONNECTION_REFUSED'


class EmptyDatasetError(DatabaseException):
    error_code = 'DB_EMPTY_DATASET'