import os
from dotenv import load_dotenv

load_dotenv()
URL = os.getenv("DATABASE_URL", "sqlite:///./local.db")
SECRET = os.getenv("JWT_SECRET", "")
if len(SECRET) < 32 or (
    os.getenv("RENDER") and not URL.startswith("postgresql+psycopg://")
):
    raise RuntimeError(
        "Set JWT_SECRET (32+ characters) and configure PostgreSQL on Render"
    )

DRIVE_ROOT_FOLDER_ID = os.getenv("GOOGLE_DRIVE_ROOT_FOLDER_ID")
DRIVE_PROFILE_FOLDER = "Profile_Images"
DRIVE_SPONSOR_FOLDER = "Sponsor_Documents"
