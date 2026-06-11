from typing import Optional

class F1StrategyException(Exception):
    error_code:str = 'INTERNAL SERVER ERROR'
    """Базовое исключение для всего приложения"""
    def __init__(self, message: str, original_exception: Optional[Exception] = None):
        super().__init__(message)
        self.message = message
        self.original_exception = original_exception

    def __str__(self) -> str:
        base_msg = f'[{self.error_code}: {self.message}]'
        if self.original_exception:
            base_msg += f'Причина: {type(self.original_exception).__name__}: {self.original_exception}'
        
        return base_msg