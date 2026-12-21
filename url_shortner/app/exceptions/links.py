from fastapi import status
from app.exceptions.base import AppError


class LinkCreationError(AppError):
    status_code = status.HTTP_503_SERVICE_UNAVAILABLE


class LinkNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND


class LinkExpiredError(AppError):
    status_code = status.HTTP_410_GONE

class EmailAlreadyExistsError(AppError):
    status_code = status.HTTP_409_CONFLICT


class UserNotFoundError(AppError):
    status_code = status.HTTP_404_NOT_FOUND


class InvalidCredentialsError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED


class AuthenticationRequiredError(AppError):
    status_code = status.HTTP_401_UNAUTHORIZED


class PermissionDeniedError(AppError):
    status_code = status.HTTP_403_FORBIDDEN
    
class PasswordHashingError(AppError):
    status_code = status.HTTP_500_INTERNAL_SERVER_ERROR