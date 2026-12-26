class AppError(Exception):
    def __init__(self, message: str, status_code: int = 400, expose: bool = True):
        self.message = message
        self.status_code = status_code
        self.expose = expose
        super().__init__(message)
