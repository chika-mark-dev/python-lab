import bcrypt
from app.exceptions.links import PasswordHashingError

def hash_password(password):
    try:
        hashed = bcrypt.hashpw(password.encode("utf-8"), bcrypt.gensalt(rounds=12))
        return hashed.decode("utf-8")
    except (ValueError, TypeError) as exc:
        raise PasswordHashingError("Password hashing failed") from exc

def verify_password(plain_password, hashed_password):
    return bcrypt.checkpw(plain_password.encode("utf-8"), hashed_password.encode("utf-8"))