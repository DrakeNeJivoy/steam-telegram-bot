class TestUseCase:
    def __init__(self, repo):
        self.repo = repo

    async def execute(self):
        return self.repo.get_all()