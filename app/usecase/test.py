class TestUseCase:
    def __init__(self, repo, cache, steam_api):
        self.repo = repo
        self.cache = cache
        self.steam_api = steam_api

    async def execute(self, telegram_id):
        if await self.cache.get(telegram_id) is not None:
            games = await self.cache.get(telegram_id)
        else:
            user = self.repo.get(telegram_id)

            data = await self.steam_api.steam_request(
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

        return games
