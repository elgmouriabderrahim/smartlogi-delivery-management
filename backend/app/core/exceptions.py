"""Business exceptions. They know nothing about FastAPI."""


class AppError(Exception):
    status_code = 400
    code = "application_error"

    def __init__(self, message: str) -> None:
        super().__init__(message)
        self.message = message


class NotFoundError(AppError):
    status_code = 404
    code = "not_found"


class ConflictError(AppError):
    status_code = 409
    code = "conflict"


class BusinessRuleError(AppError):
    status_code = 422
    code = "business_rule_violation"


class AuthenticationError(AppError):
    status_code = 401
    code = "unauthorized"


class ExternalServiceError(AppError):
    status_code = 502
    code = "external_service_error"


class ServiceUnavailableError(AppError):
    status_code = 503
    code = "service_unavailable"
