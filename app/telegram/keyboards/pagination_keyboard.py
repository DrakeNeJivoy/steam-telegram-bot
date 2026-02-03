from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton

def pagination_keyboard (page: int, total_pages: int, user_id):

    buttons = []

    if page > 0:
        buttons.append(
            InlineKeyboardButton(
                text='Назад',
                callback_data=f'owngame:{page - 1}:{user_id}'
            )
        )

    if page < total_pages - 1:
        buttons.append(
            InlineKeyboardButton(
                text='Вперед',
                callback_data=f'owngame:{page + 1}:{user_id}'
            )
        )

    return InlineKeyboardMarkup(inline_keyboard=[buttons])
