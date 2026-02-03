from app.interfaces.UserInterface import UserInterface
from app.services.db.model.models import User
from app.utils.exceptions import UserNotFound


class SQLUserRepo(UserInterface):

    def __init__(self, conn):
        self.conn = conn

    def save(self, user:User):

        cursor = self.conn.cursor()

        cursor.execute(
            """
            Insert into users (username, telegram_id, steam_id)
                values (?, ?, ?)
                on conflict(telegram_id)
                do update set username=excluded.username, steam_id=excluded.steam_id
            """,
            (user.username, user.telegram_id, user.steam_id)
        )

        self.conn.commit()

        return "success save"


    def get(self, telegram_id:int) -> User:
        cursor = self.conn.cursor()

        cursor.execute("""
            select username, telegram_id, steam_id
            from users
            where telegram_id=?
                    """, (telegram_id,))

        user_info = cursor.fetchone()

        if user_info is None:
            raise UserNotFound("User not found")

        user = User(
            username=user_info[0],
            telegram_id=user_info[1],
            steam_id=user_info[2]
        )

        return user

    def get_all(self):
        cursor = self.conn.cursor()

        cursor.execute("""
                       select username, telegram_id, steam_id
                       from users
                       """, )

        user_info = cursor.fetchall()

        if user_info is None:
            raise UserNotFound("User not found")

        users = [User(username=user[0],
                      telegram_id=user[1],
                      steam_id=user[2]) for user in user_info]

        return users