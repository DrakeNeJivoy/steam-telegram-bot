from app.utils.exceptions import UserNotFound, SteamRequestError

class OwnedGamesUseCase:
    def __init__(self, user_repo, steam_api, cache):
        self.steam_api = steam_api
        self.user_repo = user_repo
        self.cache = cache

    async def execute(self, telegram_id):
        if await self.cache.get(telegram_id) is not None:
            games = await self.cache.get(telegram_id)
        else:
            user = self.user_repo.get(telegram_id)

            data =  await self.steam_api.steam_request(
                path="/IPlayerService/GetOwnedGames/v0001",
                steamid=user.steam_id,
                format="json",
                include_appinfo="true",
                include_played_free_games="true",
            )

            games = data.get("response", {}).get("games", {})

            if not games:
                raise Exception("Steam not found or games not found")

            await self.cache.set(telegram_id, games)

        return [{
            'game_name':game.get("name"),
            'playtime':game.get("playtime_forever")/60,
            'playtime_2weeks': game.get("playtime_2weeks"),
            'id': game.get("appid"),
        } for game in games]
