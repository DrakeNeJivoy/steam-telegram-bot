from app.utils.exceptions import UserNotFound, SteamRequestError, ArgError, ListError
import random

class GamesRouletteUseCase:
    def __init__(self, user_repo, steam_api, cache, owned_games_uc):
        self.steam_api = steam_api
        self.user_repo = user_repo
        self.cache = cache
        self.owned_games_uc = owned_games_uc
        self.ops = {
            ">": lambda *args: args[0] >= args[1],
            "<": lambda *args: args[0] <= args[1],
            "range": lambda *args: args[1] <= args[0] <= args[2]
        }

    async def execute(self, telegram_id, operation, *arguments):
        filter_value = []

        try:
            if arguments:
                for argument in arguments:
                    filter_value.append(int(argument))
        except ValueError:
            raise ArgError("Incorrect arguments")

        if await self.cache.get(telegram_id) is not None:
            games = await self.cache.get(telegram_id)
        else:
            user = self.user_repo.get(telegram_id)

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


        match operation:
            case "all":
                filtered_games = games
            case ">":
                filtered_games = await self.game_enum(games, operation, *filter_value)
            case "<":
                filtered_games = await self.game_enum(games, operation, *filter_value)
            case "range":
                filtered_games = await self.game_enum(games, operation, *filter_value)
            case _: raise ArgError("Invalid operation")

        game_count = len(filtered_games)

        if game_count <= 1:
            roll = 0
        else:
            roll = random.randint(0, game_count - 1)
        try:
            game = filtered_games[roll]
        except IndexError:
            raise ListError("Empty list")

        return {
            'game_name': game.get("name"),
            'playtime': round(game.get("playtime_forever") / 60, 2),
            'playtime_2weeks': game.get("playtime_2weeks"),
            'id': game.get("appid"),
        }

    async def game_enum(self, games, ops, *args):
        filtered_games = []
        try:
            for game in games:
                if self.ops[ops](game.get('playtime_forever')/60, *args):
                    filtered_games.append(game)
        except IndexError:
            raise ArgError("Incorrect arguments")
        except TypeError:
            raise ArgError("Incorrect arguments")

        return filtered_games



