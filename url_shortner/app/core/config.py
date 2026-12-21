import os
from dotenv import load_dotenv

load_dotenv()

BASE_URL = os.getenv("LOCAL_BASE_URL")
DATABASE_URL = os.getenv("DATABASE_URL")
