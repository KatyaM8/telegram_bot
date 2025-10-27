from aiogram import Router, types
from aiogram.fsm.context import FSMContext
from aiogram.types import ReplyKeyboardRemove
from states import RecipeStates    
from keyboards import kb_models, kb_dish_types, kb_cuisines
from generation import generate_recipe 

from aiogram.filters import Command

router = Router()  # Router - отдельный "маршрутизатор", куда мы регистрируем хендлеры



@router.message(Command(commands=["start", "help"]))
async def cmd_start(message: types.Message, state: FSMContext):
    """
    Корутина-обработчик команды /start или /help.

    Принимает:
        message (types.Message) — объект входящего сообщения от пользователя.
        state (FSMContext) — контекст конечного автомата (FSM), хранит текущее состояние диалога.

    Назначение:
        - Очищает предыдущее состояние пользователя (если он уже что-то вводил ранее).
        - Отправляет приветственное сообщение.
        - Показывает клавиатуру выбора модели (GPT или LLaMA/Qwen).
        - Устанавливает следующее состояние FSM = RecipeStates.model.
    """
    await state.clear()  # очищаем предыдущее состояние пользователя
    await message.answer(
        "👋 Привет! Я бот-помощник по рецептам.\n"
        "Выбери модель, которую хочешь использовать:",
        reply_markup=kb_models()   # показываем клавиатуру с моделями
    )
    await state.set_state(RecipeStates.model)  # переводим FSM на этап model






@router.message(RecipeStates.model)
async def process_model_choise(message: types.Message, state: FSMContext):
    """
    Обрабатывает выбор модели (LLaMA или Qwen).

    Trigger (триггер):
        Функция вызывается только если FSM находится в состоянии RecipeStates.model.

    Процесс:
        - Получает текст сообщения от пользователя.
        - Проверяет, соответствует ли он одному из текстов клавиатуры.
        - Сохраняет выбор в контекст FSM (update_data).
        - Переводит диалог на следующий шаг: выбор типа блюда.

    Особенности асинхронности:
        update_data и set_state — асинхронные операции (await),
        чтобы не блокировать event loop.

    Возвращает:
        None (но изменяет состояние FSM).
    """
    choice = message.text.strip() #Берём текст, который прислал пользователь, обрезаем пробелы по краям
    if choice not in ("Qwen 🤖", "LLaMA 🦙"):
        await message.answer("Пожалуйста, выбери модель кнопкой ниже.", reply_markup=kb_models())
        return 
    await state.update_data(model=choice)
    await message.answer("🍽️ Какой тип блюда ты хочешь приготовить?", reply_markup=kb_dish_types())
    await state.set_state(RecipeStates.dish_type)
#state.update_data(...) и state.set_state(...) — работа с асинхронным хранилищем FSM (в памяти/Redis/БД), поэтому это тоже await.
#Асинхронность нужна, чтобы бот не блокировался: пока Telegram/хранилище отвечает, event loop может обслуживать других пользователей.


@router.message(RecipeStates.dish_type)
async def process_dish_type(message: types.Message, state: FSMContext):
    """
    Обрабатывает выбор типа блюда (завтрак, обед, десерт и тд)

    FSM-триггер:
        Выполняется только если текущее состояние = dish_type.

    Действия:
        - Сохраняет тип блюда.
        - Предлагает выбрать кухню.
        - Устанавливает следующее состояние FSM.

    Параметры:
        message (types.Message): содержит текст пользователя.
        state (FSMContext): хранилище FSM между шагами.

    Асинхронность:
        Каждая операция с FSM и отправкой сообщений выполняется через await.
    """
    dish = message.text.strip()
    #TO DO:проверка
    await state.update_data(dish_type=dish) #Сохраняем данные во временное хранилище для этого конкретного пользователя.
    #то есть dish_type = dish хранится внутри FSM, чтобы использовать позже (при генерации рецепта).
    # почему await - запись может быть медленной → должна быть неблокирующей
    await message.answer("🌍 Хорошо! Какую кухню ты предпочитаешь?", reply_markup=kb_cuisines())
    await state.set_state(RecipeStates.cuisine)


@router.message(RecipeStates.cuisine)
async def process_cuisine(message: types.Message, state: FSMContext):
    """
    Обрабатывает выбор кухни (русская, итальянская и т.д.)

    Логика:
        - Сохраняет выбор в FSM.
        - Убирает клавиатуру (так как дальше пользователь вводит текст вручную).
        - Переводит FSM в состояние ingredient.

    """
    cuisine = message.text.strip()
    await state.update_data(cuisine=cuisine)
    await message.answer(
        "🥕 Отлично! Укажи основной ингредиент (например: курица, картошка, паста):",
        reply_markup=ReplyKeyboardRemove()  # убираем кнопки, теперь пользователь вводит текст руками
    )
    await state.set_state(RecipeStates.ingredient)




#Этот декоратор говорит aiogram: вызывать функцию только если пользователь находится в состоянии ingredient.
@router.message(RecipeStates.ingredient)
async def process_ingredient(message: types.Message, state: FSMContext):
    """
    Финальный этап FSM: пользователь вводит основной ингредиент.

    Действия:
        1. Сохраняем данные.
        2. Считываем всю накопленную информацию (model, dish_type, cuisine, ingredient).
        3. Асинхронно вызываем функцию генерации рецепта.
        4. Отправляем ответ пользователю.
        5. Очищаем FSM (диалог завершён).

    Асинхронность:
        - generate_recipe — корутина (запрос к API).
        - message.answer — отправка ответа без блокировки.
        - state.get_data и state.clear — асинхронные операции с FSM.

    Возвращает:
        None. Эффект — отправка сообщения с результатом.
    """
    ingredient = message.text.strip()
    await state.update_data(ingredient=ingredient)

    user_data = await state.get_data() #возвращает словарь с тем, что я раньше положила через update_data
    model_choice = user_data["model"]
    dish_type = user_data["dish_type"]
    cuisine = user_data["cuisine"]

    await message.answer("🔎 Генерирую рецепт... Подожди немного ⏳")

    try:
        result = await generate_recipe(
            model_choice=model_choice,
            dish_type=dish_type,
            cuisine=cuisine,
            ingredient=ingredient
        )
    except Exception as e:
        await message.answer(f"⚠️ Ошибка при запросе к модели:\n<code>{e}</code>")
        await state.clear()
        return
    

    await message.answer(result)
    await state.clear()  # сбрасываем состояние








