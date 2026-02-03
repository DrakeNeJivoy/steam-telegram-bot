from abc import ABC, abstractmethod

class SteamInterface(ABC):

    @abstractmethod
    def get(self, steam_id):
        pass