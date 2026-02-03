from aiogram import Bot, Dispatcher, Router
from aiogram.filters import Command
from aiogram import F


def create_bot(token, handlers):

    bot = Bot(token=token)
    dp = Dispatcher()
    router = Router()

    router.message.register(handlers.start, Command("start"))
    router.message.register(handlers.steam, Command("steam"))
    router.message.register(handlers.whoami, Command("whoami"))
    router.message.register(handlers.summary, Command("summary"))
    router.message.register(handlers.owngame, Command("myowngame"))
    router.message.register(handlers.reg_users_in_this_chat, Command("reg_users"))
    router.message.register(handlers.roll_game, Command("roll"))
    router.message.register(handlers.test, Command("test"))

    router.callback_query.register(
        handlers.owngame_callback,
        F.data.startswith("owngame:")
    )

    dp.include_router(router)

    return bot, dp
