import asyncio
from aiogram import Bot, Dispatcher
from config import TG_TOKEN  
from handlers import router  
from aiogram.client.default import DefaultBotProperties


async def main():

    # Создаю экземпляр бота
    bot = Bot(
        token=TG_TOKEN,
        default=DefaultBotProperties(parse_mode="HTML") 
    )

    #Создание диспетчера(принимает входящие обновления от telegram)
    dp = Dispatcher()

    # Регистрирую роутер 
    dp.include_router(router)

    print("Бот запущен и ожидает сообщения...")

    await dp.start_polling(bot)


if __name__ == "__main__":
    try:
        asyncio.run(main())
    except KeyboardInterrupt:
        print("Бот остановлен вручную.")
