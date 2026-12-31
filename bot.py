import os
import asyncio
import logging
from aiogram import Bot, Dispatcher, types
from aiogram.filters import CommandStart
from aiogram.types import InlineKeyboardMarkup, InlineKeyboardButton, WebAppInfo

TOKEN = os.getenv("BOT_TOKEN")
CHANNEL = "@nactve"
APP_URL = "https://nactvee-netizen.github.io/nactve/"

logging.basicConfig(level=logging.INFO)

bot = Bot(token=TOKEN)
dp = Dispatcher()


def language_keyboard():
    return InlineKeyboardMarkup(inline_keyboard=[
        [
            InlineKeyboardButton(text="🇷🇺 Русский", callback_data="lang_ru"),
            InlineKeyboardButton(text="🇬🇧 English", callback_data="lang_en")
        ]
    ])


@dp.message(CommandStart())
async def start(message: types.Message):
    await message.answer(
        "Добро пожаловать в NACTVE!\n\nВыбери язык / Choose language:",
        reply_markup=language_keyboard()
    )


@dp.callback_query(lambda c: c.data in ["lang_ru", "lang_en"])
async def choose_language(callback: types.CallbackQuery):
    ru = callback.data == "lang_ru"

    text = (
        "Чтобы продолжить, подпишись на наш канал."
        if ru else
        "Subscribe to our channel to continue."
    )

    keyboard = InlineKeyboardMarkup(inline_keyboard=[
        [InlineKeyboardButton(
            text="Подписаться" if ru else "Subscribe",
            url="https://t.me/nactve"
        )],
        [InlineKeyboardButton(
            text="Проверить подписку" if ru else "Check subscription",
            callback_data="check_subscription"
        )]
    ])

    await callback.message.answer(text, reply_markup=keyboard)
    await callback.answer()


@dp.callback_query(lambda c: c.data == "check_subscription")
async def check_subscription(callback: types.CallbackQuery):
    try:
        member = await bot.get_chat_member(CHANNEL, callback.from_user.id)

        if member.status in ["member", "administrator", "creator"]:
            keyboard = InlineKeyboardMarkup(inline_keyboard=[
                [InlineKeyboardButton(
                    text="🎰 Открыть NACTVE" if callback.from_user.language_code == "ru" else "🎰 Open NACTVE",
                    web_app=WebAppInfo(url=APP_URL)
                )]
            ])

            await callback.message.answer(
                "Добро пожаловать! Подписка подтверждена. 🎉"
                if callback.from_user.language_code == "ru"
                else "Welcome! Subscription confirmed. 🎉",
                reply_markup=keyboard
            )
        else:
            await callback.answer("Сначала подпишись на канал!", show_alert=True)

    except Exception:
        await callback.answer(
            "Не удалось проверить подписку. Попробуй позже.",
            show_alert=True
        )


async def main():
    if not TOKEN:
        raise RuntimeError("BOT_TOKEN не задан в настройках Render")
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())
