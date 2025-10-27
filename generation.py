from __future__ import annotations
from typing import List, Dict
from config import HF_TOKEN, HF_LLAMAMODEL, HF_QWENMODEL
from huggingface_hub import AsyncInferenceClient



#HF_TOKEN = os.getenv("HF_TOKEN") 
#HF_LLAMAMODEL = os.getenv("HF_LLAMAMODEL", "IlyaGusev/saiga_llama3_8b")
#HF_GPTMODEL = os.getenv("HF_GPTMODEL", "Qwen/Qwen2-7B-Instruct")

if not HF_TOKEN:
    raise RuntimeError("HF_TOKEN не найден. Добавьте его в .env")



#создаю клиентов
llama_client = AsyncInferenceClient(model = HF_LLAMAMODEL, token = HF_TOKEN)
qwen_client = AsyncInferenceClient(
    model=HF_QWENMODEL,
    token=HF_TOKEN
)


TELEGRAM_MSG_LIMIT = 4096 #проверить




def cut_message(text: str) -> str:
    """
    Обрезает текст, если он превышает лимит Telegram.

    Параметры:
        text (str): Исходный сгенерированный текст.

    Возвращает:
        str: Укороченный текст с предупреждением.
    """
    if len(text) <= TELEGRAM_MSG_LIMIT:
        return text
    cut = text[:TELEGRAM_MSG_LIMIT]
    last_nl = cut.rfind("\n")
    if last_nl > 1000:
        cut = cut[:last_nl]
        #Не дает обрезать в самом начале текста
        # Если переносы только в начале - лучше обрезать по символам
    return cut + "\n\n...(укорочено из-за лимита Telegram)"



def _user_instruction(dish_type: str, cuisine: str, ingredient: str) -> str:
    """
    Формирует универсальную текстовую инструкцию (prompt) для обеих моделей.

    Принимает:
        dish_type (str)  — тип блюда (например: завтрак, обед, десерт)
        cuisine (str)    — стиль кухни (русская, итальянская и т.д.)
        ingredient (str) — основной ингредиент

    Возвращает:
        str: Сформулированная задача для модели в виде текстового запроса.
    """
    return (
        "Сформируй понятный и практичный рецепт на русском языке:\n"
        "— Название (1 строка)\n"
        "— Ингредиенты c примерными количествами (кратко)\n"
        "— Пошаговая инструкция (5–8 шагов, нумерованно)\n"
        "Пиши без воды, сразу по делу; избегай экзотики, если не просили.\n"
        f"Задача: {dish_type.lower()} в стиле {cuisine.lower()}, главный ингредиент: {ingredient}."
    )



def _llama_messages(dish_type: str, cuisine: str, ingredient: str) -> List[Dict[str, str]]:

    """
    Формирует список сообщений (диалоговый формат), совместимый с чатовой моделью LLaMA.

    Возвращает:
        List[Dict[str, str]]: сообщения с ролями system и user.
    """
    return [
        {
            "role": "system",
            "content": "Ты — кулинарный помощник. Генерируешь структурированные рецепты и короткие советы по подаче."
        },
        {
            "role": "user",
            "content": _user_instruction(dish_type, cuisine, ingredient)
        },
    ]




async def _generate_with_llama(dish_type: str, cuisine: str, ingridient: str) -> str:
    """
    Генерация рецепта с использованием модели LLaMA (chat-completion API).


    Возвращает:
        str: Сгенерированный рецепт (обрезанный при необходимости).
    """
    msgs = _llama_messages(dish_type, cuisine, ingridient)

    resp = await llama_client.chat_completion(
        messages = msgs,
        temperature=0.2,
        top_p=0.9,
        max_tokens=1024, )
    
    text = resp.choices[0].message.content.strip()
    return cut_message(text)




async def _generate_with_qwen(dish_type: str, cuisine: str, ingredient: str) -> str:
    """
    Генерация рецепта с использованием модели Qwen (GPT-семейство).

    Возвращает:
        str: Сгенерированный рецепт.
    """

    messages = [
        {"role": "system", "content": "Ты — кулинарный помощник, отвечаешь строго по структуре рецептов."},
        {"role": "user", "content": _user_instruction(dish_type, cuisine, ingredient)}
    ]

    resp = await qwen_client.chat_completion(
        messages=messages,
        temperature=0.7,   
        top_p=0.8,
        max_tokens=1024
    )

    text = resp.choices[0].message.content.strip()
    return cut_message(text)




async def generate_recipe(
    model_choice: str,
    dish_type: str,
    cuisine: str,
    ingredient: str
) -> str:
    """
    Универсальная функция выбора модели и запуска генерации рецепта.

    Принимает:
        model_choice (str): выбор пользователя ("LLaMA 🦙" или "Qwen 🤖")
        dish_type, cuisine, ingredient: параметры рецепта

    Возвращает:
        str: Сгенерированный рецепт или сообщение об ошибке выбора модели.

    """
    if model_choice == "LLaMA 🦙":
        return await _generate_with_llama(dish_type, cuisine, ingredient)
    elif model_choice == "Qwen 🤖":
        return await _generate_with_qwen(dish_type, cuisine, ingredient)
    else:
        return "Неизвестная модель. Выбери на клавиатуре: Qwen 🤖 или LLaMA 🦙."
    
