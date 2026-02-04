import asyncio
import aiohttp

from app.config.settings import Settings
from app.telegram.bot import create_bot
from runner import build_app
from app.services.steamapi.steam_api_request import SteamAPI
from app.services.cache.redis_cache import RedisCache


async def main():

    session = aiohttp.ClientSession(
        timeout=aiohttp.ClientTimeout(total=10)
    )

    steam_api = SteamAPI(
        session=session,
        api_key=Settings.Steam_API_KEY
    )

    cache = RedisCache(url=Settings.Redis_URL)

    await cache.ping()

    handler = build_app(steam_api, cache)

    bot, dp = create_bot(Settings.Bot_API_KEY, handler)

    try:
        await dp.start_polling(bot)
    finally:
        await session.close()

if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Bot stopped manually")
