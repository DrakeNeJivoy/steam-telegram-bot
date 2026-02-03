class BotException(Exception):
    pass

class UserNotFound(BotException):
    pass

class SteamRequestError(BotException):
    pass

class ArgError(BotException):
    pass

class ListError(BotException):
    pass