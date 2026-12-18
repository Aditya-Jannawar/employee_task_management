import os
from dotenv import load_dotenv

# Load variables from the project's root .env file.
load_dotenv()

DATABASE_URL = os.getenv("DATABASE_URL")
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
ACCESS_TOKEN_EXPIRE_MINUTES = int(
    os.getenv("ACCESS_TOKEN_EXPIRE_MINUTES", "30")
)

if not DATABASE_URL:
    raise ValueError("DATABASE_URL is not configured in the .env file")

if not JWT_SECRET_KEY:
    raise ValueError(
        "JWT_SECRET_KEY is missing. Generate one and add it to your .env file."
    )
