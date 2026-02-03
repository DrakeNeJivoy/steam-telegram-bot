from abc import ABC, abstractmethod
from app.services.db.model.models import User


class UserInterface(ABC):

    @abstractmethod
    def save(self, user: User) -> None:
        pass

    @abstractmethod
    def get(self, telegram_id:int) -> User:
        pass