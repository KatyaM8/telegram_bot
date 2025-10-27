
from aiogram.fsm.state import State, StatesGroup

class RecipeStates(StatesGroup):
    model = State()       # 1. Выбор модели (Qwen/LLaMA)
    dish_type = State()   # 2. Тип блюда (завтрак/обед/ужин/десерт)
    cuisine = State()     # 3. Кухня (итальянская/японская/...)
    ingredient = State()  # 4. Основной ингредиент (ввод текстом)
    generate = State()    # 5. Генерация рецепта и ответ