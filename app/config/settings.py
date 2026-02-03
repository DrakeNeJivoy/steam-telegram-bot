from dotenv import load_dotenv
from os import getenv

load_dotenv()

class Settings:
    Bot_API_KEY = getenv("BOT_API_KEY")
    Steam_API_KEY = getenv("STEAM_API_KEY")
    Redis_URL = getenv("REDIS_URL", "redis://localhost:6379")
    STEAM_LINKED_URL = getenv("STEAM_LINKED_URL")