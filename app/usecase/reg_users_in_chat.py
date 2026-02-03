from aiogram.types import Message
from aiogram.exceptions import TelegramBadRequest

class RegUsersUseCase:
    def __init__(self, repo, steam_api):
        self.repo = repo
        self.steam_api = steam_api

    async def execute(self, message: Message):
        data = self.repo.get_all()

        users_in_chat = []
        users_id = []
        for user in data:
            try:
                member = await message.bot.get_chat_member(
                    chat_id=message.chat.id,
                    user_id=user.telegram_id
                )
                if member.status != 'left' and member.status != 'kicked':
                    users_in_chat.append(user)
                    users_id.append(user.steam_id)
            except TelegramBadRequest:
                pass

        steam_users = await self.get_steam_users(users_id)

        result = await self.merge_users(users_in_chat, steam_users)

        return result

    async def get_steam_users(self, users_id: list) -> list:
        data = await self.steam_api.steam_request(
            path="/ISteamUser/GetPlayerSummaries/v0002",
            steamids=str(users_id)
        )

        players = data.get("response", {}).get("players", {})

        if not players:
            raise SteamRequestError()

        return players

    async def merge_users(self, users: list, steam_users: list):
        dict_map = {item["steamid"]: item for item in steam_users}

        result = []

        for user in users:
            data = dict_map.get(str(user.steam_id))
            if data:
                result.append({
                    "steam_id": user.steam_id,
                    "tg_username": user.username,
                    "steam_username": data.get("personaname"),
                    "url": data.get("profileurl"),
                    "in_game": data.get("gameextrainfo"),
                })

        return result
