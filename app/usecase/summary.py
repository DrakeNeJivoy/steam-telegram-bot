from app.utils.exceptions import SteamRequestError


class SummaryUseCase:
    def __init__(self, user_repo, steam_api):
        self.steam_api = steam_api
        self.user_repo = user_repo

    async def execute(self, telegram_id):
        user = self.user_repo.get(telegram_id)

        data =  await self.steam_api.steam_request(
            path="/ISteamUser/GetPlayerSummaries/v0002",
            steamids=user.steam_id
        )

        players = data.get("response", {}).get("players", {})

        if not players:
            raise SteamRequestError()

        player = players[0]

        return {
            "nickname": player.get("personaname"),
            "steamid": player.get("steamid"),
            "profile_url": player.get("profileurl"),
            "avatar": player.get("avatarfull")
        }
