import secrets
import string
CODE_LENGTH = 7
MAX_ATTEMPTS = 5

def generate_short_code(length=CODE_LENGTH):
    characters = string.ascii_letters + string.digits

    return ''.join(
        secrets.choice(characters)
        for _ in range(length)
    )