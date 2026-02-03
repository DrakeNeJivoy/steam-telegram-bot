from app.services.db.model.models import User

class StartCommandUseCase:

    def __init__(self, repo):
        self.repo = repo

    async def execute(self, telegram_user, args):

        if not args:
            return None

        info = args.split("_")

        new_user = User(
            username=telegram_user.username,
            steam_id=info[1],
            telegram_id=telegram_user.id,
        )

        self.repo.save(new_user)

        return new_user

    async def check(self, telegram_id):
        return self.repo.get(telegram_id)
