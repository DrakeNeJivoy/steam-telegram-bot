import aiohttp

class SteamAPIError(Exception):
    pass

class SteamAPI:

    BASE_URL = "http://api.steampowered.com"

    def __init__(self, session, api_key):
        self.session = session
        self.api_key = api_key

    async def steam_request(self, path, **params):
        try:
            params["key"] = self.api_key

            async with self.session.get(
                self.BASE_URL + path,
                params=params
            ) as resp:
                return await resp.json()

            resp.raise_for_status()
            return await resp.json()

        except aiohttp.ClientResponseError as e:
            raise SteamAPIError(
                f"Steam returned {e.status}"
            )

        except aiohttp.ClientError as e:
            raise SteamAPIError(
                f"Steam connection failed"
            )


