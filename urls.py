import os

from dotenv import load_dotenv


load_dotenv()

BASE_URL = os.getenv("BASE_URL", "https://qa-stellarburgers.education-services.ru")
API_URL = os.getenv("API_URL", f"{BASE_URL}/api")
