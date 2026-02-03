class WhoAmIUseCase:
    def __init__(self, repo):
        self.repo = repo

    async def execute(self, telegram_id):
        return self.repo.get(telegram_id)