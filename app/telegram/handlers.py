from aiogram.filters import Command, CommandObject
from aiogram.types import Message, InlineKeyboardMarkup, CallbackQuery
from aiogram.utils.keyboard import InlineKeyboardBuilder

from app.config.settings import Settings
from app.utils.build_game_pages import build_game_pages
from app.telegram.keyboards.pagination_keyboard import pagination_keyboard
from app.utils.exceptions import BotException, UserNotFound, SteamRequestError, ArgError, ListError
from aiogram.exceptions import TelegramBadRequest
from aiogram.enums import ParseMode

from app.orm.queryset_orm import QuerySetORM


class TelegramHandlers:

    def __init__(self,
                 start_uc,
                 whoami_uc,
                 summary_uc,
                 owngame_uc,
                 reg_users_uc,
                 roulette_uc,
                 test_uc):
        self.start_uc = start_uc
        self.whoami_uc = whoami_uc
        self.summary_uc = summary_uc
        self.owngame_uc = owngame_uc
        self.test_uc = test_uc
        self.reg_users_uc = reg_users_uc
        self.roulette_uc = roulette_uc

    async def start(self, message: Message):

        args = message.text.split(maxsplit=1)

        payload = args[1] if len(args) > 1 else None

        try:
            is_linked = await self.start_uc.check(message.from_user.id)
        except UserNotFound:
            is_linked = False

        if payload:
            user = await self.start_uc.execute(message.from_user, payload)
            if not is_linked:
                await message.answer("Steam привязан")
            else:
                await message.answer("Steam обновлен")

        elif not is_linked:
            await message.answer(f"Привет, {message.from_user.first_name}! \nПривяжи свой стим через /steam")
        else:
            await message.answer(f"Привет, {message.from_user.first_name}!")

    async def steam(self, message: Message):

        steam_login_url = (
            Settings.STEAM_LINKED_URL
        )

        kb = InlineKeyboardBuilder()
        kb.button(
            text="Привязать Steam",
            url=steam_login_url
        )

        await message.answer(
            "Привяжи Steam:",
            reply_markup=kb.as_markup()
        )

    async def whoami(self, message: Message):
        try:
            user = await self.whoami_uc.execute(message.from_user.id)

            await message.answer(
                f"Ты привязан {user.username}!"
            )
        except UserNotFound:
            await message.answer("Ты не привязан")

    async def summary(self, message: Message):

        try:
            summary = await self.summary_uc.execute(message.from_user.id)

            text = (
                f"🎮 Ник: {summary['nickname']}\n"
                f"🆔 SteamID: {summary['steamid']}\n"
                f"🔗 Профиль: {summary['profile_url']}"
            )

            await message.answer_photo(
                photo=summary["avatar"],
                caption=text,
            )

        except UserNotFound as e:
            print(e)
            await message.answer("❌ Твой аккаунт не привязан\nПривяжи его через /steam")
        except SteamRequestError as e:
            print(e)
            await message.answer("❌ Профиль Steam не найден")

    async def owngame(self, message: Message):

        page = 0

        try:
            games = await self.owngame_uc.execute(message.from_user.id)

            games.sort(key=lambda x: x["playtime"], reverse=True)

            text, total_pages = build_game_pages(games, page=page)

            await message.answer(
                text=text,
                reply_markup=pagination_keyboard(page, total_pages, user_id=message.from_user.id)
            )
        except UserNotFound as e:
            print(e)
            await message.answer("❌ Твой аккаунт не привязан\nПривяжи его через /steam")
        except SteamRequestError as e:
            print(e)
            await message.answer("❌ Профиль Steam или игры не найдены")

    async def owngame_callback(self, callback: CallbackQuery):

        page = int(callback.data.split(":")[1])
        user_id = int(callback.data.split(":")[2])

        games = await self.owngame_uc.execute(user_id)

        if not games or isinstance(games, str):
            await callback.answer("Данные недоступны", show_alert=True)
            return

        games.sort(key=lambda x: x["playtime"], reverse=True)

        text, total_pages = build_game_pages(games, page)

        await callback.message.edit_text(
            text=text,
            reply_markup=pagination_keyboard(page, total_pages, user_id=user_id),
        )

        await callback.answer(cache_time=2)

    async def reg_users_in_this_chat(self, message: Message):
        try:
            users_in_chat = await self.reg_users_uc.execute(message)

            text = ('Зарегистрированные пользователи в этом чате:\n'
                    + '\n'.join('@' + data.get("tg_username")
                    + f': <a href="{data.get("url")}">{data.get("steam_username")}</a>'
                    + (
                    f"\nСейчас играет в: {data['in_game']}"
                    if data['in_game'] is not None else ""
                    )
                    for data in users_in_chat))

            await message.answer(text, parse_mode=ParseMode.HTML)
        except UserNotFound as e:
            print(e)
            await message.answer("❌ Твой аккаунт не привязан\nПривяжи его через /steam")
        except SteamRequestError as e:
            print(e)
            await message.answer("❌ Ошибка в привязке профиля Steam")

    async def roll_game(self, message: Message,  command: CommandObject):
        try:
            args = command.args.split()
        except AttributeError:
            await message.answer('Данная команда выбирает игру из вашей библиотеке по указанному диапозону в часах\n'
                                 'Для использования этой команды укажите аргументы\n'
                                 '"< (число)" - Меньше числа\n'
                                 '"> (число)" - Больше числа\n'
                                 '"range (от числа) (до числа)" - В диапозоне\n'
                                 '"all" - Для всех игр\n'
                                 )
            return

        operation = args[0]
        values = args[1:]

        try:
            game = await self.roulette_uc.execute(message.from_user.id, operation, *values)

            await message.answer(f'Выпавшая игра:\n'
                                 f'{game.get("game_name")}\n'
                                 f'Ранее наиграно:{game.get("playtime")} часов\n'
                                 + (
                                     f"За последние 2 недели: {game.get('playtime_2weeks')} минут"
                                     if game.get('playtime_2weeks') is not None else ""
                                 )
                                 )

        except UserNotFound as e:
            print(e)
            await message.answer("❌ Пользователь не найден")
        except SteamRequestError as e:
            print(e)
            await message.answer("❌ Ошибка в привязке профиля Steam")
        except ArgError as e:
            print(e)
            await message.answer("Неверный формат аргументов")
        except ListError as e:
            print(e)
            await message.answer("У вас нет игры в диапозоне, либо диапозон неверно указан")

    async def test(self, message: Message):
        test_data = await self.test_uc.execute(message.from_user.id)

        data = QuerySetORM(test_data).filter(name__contains='Rain').values("name", 'playtime_forever')

        print(data)

        # text = '\n'.join('@' + data.username for data in test_data)

        await message.answer("\n".join(game.get("name") for game in data))
