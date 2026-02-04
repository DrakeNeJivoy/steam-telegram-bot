from app.services.cache.redis_cache import RedisCache
from app.services.db.sqlite.connection import create_connection
from app.services.db.sqlite.init_db import init_db
from app.services.db.sqlite.user_repo import SQLUserRepo

from app.usecase.start_command import StartCommandUseCase
from app.usecase.whoami import WhoAmIUseCase
from app.usecase.summary import SummaryUseCase
from app.usecase.owned_games import OwnedGamesUseCase
from app.usecase.reg_users_in_chat import  RegUsersUseCase
from app.usecase.test import TestUseCase
from app.usecase.game_roulette import GamesRouletteUseCase

from app.telegram.handlers import TelegramHandlers

def build_app(steam_api, cache: RedisCache):

    print("INIT DB...")
    init_db()

    print("CONNECT DB...")
    conn = create_connection()

    print("DONE")
    user_repo = SQLUserRepo(conn)

    start_uc = StartCommandUseCase(user_repo)
    whoami_uc = WhoAmIUseCase(user_repo)

    summary_uc = SummaryUseCase(user_repo, steam_api)
    owngame_uc = OwnedGamesUseCase(user_repo, steam_api, cache)
    roulette_uc = GamesRouletteUseCase(user_repo, steam_api, cache, owngame_uc)

    reg_users_uc = RegUsersUseCase(user_repo, steam_api)


    test_uc = TestUseCase(user_repo, cache, steam_api)

    handlers = TelegramHandlers(
        start_uc=start_uc,
        whoami_uc=whoami_uc,
        summary_uc=summary_uc,
        owngame_uc=owngame_uc,
        roulette_uc=roulette_uc,
        reg_users_uc=reg_users_uc,
        test_uc=test_uc,
    )

    return handlers

if __name__ == "__main__":
    print(build_app())