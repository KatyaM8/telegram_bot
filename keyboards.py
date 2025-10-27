
from aiogram.types import ReplyKeyboardMarkup, KeyboardButton


def kb_models()-> ReplyKeyboardMarkup:
    """
    Создает клавиатуру для выбора модели языковой модели.

    Возвращает:
        ReplyKeyboardMarkup:
            Интерактивная клавиатура с кнопками:
            - "Qwen 🤖" (модель семейства GPT)
            - "LLaMA 🦙" (модель семейства LLaMA)

    """
    return ReplyKeyboardMarkup(
        keyboard=[[KeyboardButton(text="Qwen 🤖"), KeyboardButton(text="LLaMA 🦙")]],
        resize_keyboard=True #автоматическое подстраивание размеров под экран пользователя
    )

def kb_dish_types()-> ReplyKeyboardMarkup:
    """
    Создает клавиатуру выбора типа блюда.

    Возвращает:
        ReplyKeyboardMarkup:
            Клавиатура с вариантами:
            - Завтрак, Обед
            - Ужин, Десерт
    """
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Завтрак"), KeyboardButton(text="Обед")],
            [KeyboardButton(text="Ужин"), KeyboardButton(text="Десерт")]
        ],
        resize_keyboard=True
    )

def kb_cuisines()-> ReplyKeyboardMarkup:
    """
    Создает клавиатуру выбора кухни мира.

    Возвращает:
        ReplyKeyboardMarkup:
            Варианты кухонь:
            - Итальянская, Японская
            - Русская, Мексиканская
            - Любая (если нет предпочтений)
    """
    return ReplyKeyboardMarkup(
        keyboard=[
            [KeyboardButton(text="Итальянская"), KeyboardButton(text="Японская")],
            [KeyboardButton(text="Русская"), KeyboardButton(text="Мексиканская")],
            [KeyboardButton(text="Любая")]
        ],
        resize_keyboard=True
    )
