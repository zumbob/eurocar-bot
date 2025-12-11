import os
import asyncio
from aiogram import Bot, Dispatcher, types, F
from aiogram.filters import Command
from aiogram.types import WebAppInfo, InlineKeyboardMarkup, InlineKeyboardButton
from aiogram.utils.keyboard import InlineKeyboardBuilder
import logging

# ================= НАСТРОЙКА =================
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Токен из переменных окружения Render
TOKEN = os.getenv('BOT_TOKEN')
if not TOKEN:
    logger.error("❌ BOT_TOKEN не найден! Добавьте в Environment Variables на Render")
    raise ValueError("BOT_TOKEN не установлен")

bot = Bot(token=TOKEN, parse_mode="HTML")
dp = Dispatcher()

# ================= БАЗА ДАННЫХ СТРАН =================
COUNTRIES = {
    "🇦🇱 Албания": "https://eurocarauto.ru/rent_car/albaniya/",
    "🇦🇿 Азербайджан": "https://eurocarauto.ru/rent_car/azerbaydzhan/",
    "🇦🇲 Армения": "https://eurocarauto.ru/rent_car/armeniya/",
    "🇧🇬 Болгария": "https://eurocarauto.ru/rent_car/bulgaria/",
    "🇧🇦 Босния и Герцеговина": "https://eurocarauto.ru/rent_car/bosniya-i-gertsegovina/",
    "🇭🇺 Венгрия": "https://eurocarauto.ru/rent_car/hungary/",
    "🇬🇷 Греция": "https://eurocarauto.ru/rent_car/greece/",
    "🇬🇪 Грузия": "https://eurocarauto.ru/rent_car/georgia/",
    "🇮🇸 Исландия": "https://eurocarauto.ru/rent_car/iceland/",
    "🇮🇹 Италия": "https://eurocarauto.ru/rent_car/italy/",
    "🇶🇦 Катар": "https://eurocarauto.ru/rent_car/qatar/",
    "🇨🇾 Кипр": "https://eurocarauto.ru/rent_car/cyprus/",
    "🇲🇺 Маврикий": "https://eurocarauto.ru/rent_car/mauritius/",
    "🇲🇰 Македония": "https://eurocarauto.ru/rent_car/macedonia/",
    "🇲🇹 Мальта": "https://eurocarauto.ru/rent_car/malta/",
    "🇲🇦 Марокко": "https://eurocarauto.ru/rent_car/morocco/",
    "🇦🇪 ОАЭ": "https://eurocarauto.ru/rent_car/uae/",
    "🇴🇲 Оман": "https://eurocarauto.ru/rent_car/oman/",
    "🇵🇹 Португалия": "https://eurocarauto.ru/rent_car/portugal/",
    "🇷🇺 Россия": "https://eurocarauto.ru/rent_car/russia/",
    "🇷🇴 Румыния": "https://eurocarauto.ru/rent_car/romania/",
    "🇸🇨 Сейшелы": "https://eurocarauto.ru/rent_car/seychelles/",
    "🇸🇽 Сен Мартен": "https://eurocarauto.ru/rent_car/saint_martin/",
    "🇷🇸 Сербия": "https://eurocarauto.ru/rent_car/serbia/",
    "🇸🇮 Словения": "https://eurocarauto.ru/rent_car/slovenia/",
    "🇹🇭 Тайланд": "https://eurocarauto.ru/rent_car/thailand/",
    "🇹🇷 Турция": "https://eurocarauto.ru/rent_car/turkey/",
    "🇭🇷 Хорватия": "https://eurocarauto.ru/rent_car/croatia/",
    "🇲🇪 Черногория": "https://eurocarauto.ru/rent_car/montenegro/",
    "🇨🇿 Чехия": "https://eurocarauto.ru/rent_car/czech/",
    "🇰🇷 Южная Корея": "https://eurocarauto.ru/rent_car/south-korea/",
    "🇿🇦 ЮАР": "https://eurocarauto.ru/rent_car/south_africa/"
}

# ================= КЛАВИАТУРА С ПАГИНАЦИЕЙ =================
ITEMS_PER_PAGE = 8  # Сколько стран показывать на одной странице

def get_countries_keyboard(page: int = 0):
    """Создает инлайн-клавиатуру с пагинацией"""
    builder = InlineKeyboardBuilder()
    
    # Получаем список стран для текущей страницы
    countries_list = list(COUNTRIES.items())
    total_pages = (len(countries_list) + ITEMS_PER_PAGE - 1) // ITEMS_PER_PAGE
    start_idx = page * ITEMS_PER_PAGE
    end_idx = start_idx + ITEMS_PER_PAGE
    
    for country_name, url in countries_list[start_idx:end_idx]:
        builder.row(
            InlineKeyboardButton(
                text=country_name,
                web_app=WebAppInfo(url=url)
            )
        )
    
    # Кнопки пагинации
    pagination_buttons = []
    if page > 0:
        pagination_buttons.append(
            InlineKeyboardButton(text="⬅️ Назад", callback_data=f"page_{page-1}")
        )
    if page < total_pages - 1:
        pagination_buttons.append(
            InlineKeyboardButton(text="Далее ➡️", callback_data=f"page_{page+1}")
        )
    
    if pagination_buttons:
        builder.row(*pagination_buttons)
    
    # Кнопка "Главное меню"
    builder.row(
        InlineKeyboardButton(text="🏠 Главное меню", callback_data="main_menu")
    )
    
    return builder.as_markup()

# ================= КОМАНДА /start =================
@dp.message(Command("start"))
async def cmd_start(message: types.Message):
    welcome_text = (
        "🚗 <b>Еврокар Авто - Аренда автомобилей</b>\n\n"
        "Арендуйте автомобили в России и за рубежом по лучшим ценам!\n\n"
        "✅ Более 30 стран\n"
        "✅ Поддержка 24/7\n"
        "✅ Полная страховка\n"
        "✅ Бесплатная отмена\n\n"
        "<i>Выберите страну для аренды:</i>"
    )
    
    await message.answer_photo(
        photo="https://eurocarauto.ru/wp-content/uploads/2023/05/logo.png",  # Замените на реальную ссылку
        caption=welcome_text,
        reply_markup=get_countries_keyboard(0)
    )

# ================= ОБРАБОТКА ПАГИНАЦИИ =================
@dp.callback_query(F.data.startswith("page_"))
async def process_pagination(callback: types.CallbackQuery):
    page = int(callback.data.split("_")[1])
    
    await callback.message.edit_reply_markup(
        reply_markup=get_countries_keyboard(page)
    )
    await callback.answer()

# ================= ВОЗВРАТ В ГЛАВНОЕ МЕНЮ =================
@dp.callback_query(F.data == "main_menu")
async def back_to_main(callback: types.CallbackQuery):
    await cmd_start(callback.message)
    await callback.answer()

# ================= КОМАНДА /menu =================
@dp.message(Command("menu"))
async def cmd_menu(message: types.Message):
    await cmd_start(message)

# ================= КОМАНДА /help =================
@dp.message(Command("help"))
async def cmd_help(message: types.Message):
    help_text = (
        "📞 <b>Контакты и поддержка</b>\n\n"
        "Сайт: <a href='https://eurocarauto.ru'>eurocarauto.ru</a>\n"
        "Телефон: +7 (XXX) XXX-XX-XX\n"
        "Email: info@eurocarauto.ru\n\n"
        "⌚ Работаем круглосуточно!\n\n"
        "Используйте /start или /menu для выбора страны"
    )
    
    await message.answer(help_text, disable_web_page_preview=True)

# ================= ЛЮБОЙ ТЕКСТ =================
@dp.message()
async def any_text(message: types.Message):
    if message.text.lower() in ["меню", "start", "countries"]:
        await cmd_start(message)
    else:
        await message.answer("Используйте /start для выбора страны аренды")

# ================= ЗАПУСК БОТА =================
async def main():
    logger.info("🚀 Бот 'Еврокар Авто' запускается...")
    try:
        await dp.start_polling(bot)
    except Exception as e:
        logger.error(f"❌ Критическая ошибка: {e}")
        raise

if __name__ == "__main__":
    asyncio.run(main())