"""
Ta'lim yo‘nalishidagi Telegram bot (aiogram bilan)
Muallif: Diyorbek uchun takomillashtirilgan versiya
Funksiyalar:
 - Asosiy menyu
 - Kurslar
 - Resurslar
 - E’lonlar
 - Profil
 - 5 ta savoldan iborat test tizimi (natija bilan)
"""

import asyncio
from aiogram import Bot, Dispatcher, types
from aiogram.types import (
    ReplyKeyboardMarkup, KeyboardButton,
    InlineKeyboardButton, InlineKeyboardMarkup
)
from aiogram.filters import Command

# --- TOKEN ---
TOKEN = "8518322378:AAHOfBXSnw4FvelJt0LBFmGlilEjNmOBkBk"  # <<< shu yerga o'z tokeningizni yozing
bot = Bot(token=TOKEN)
dp = Dispatcher()

# --- Asosiy menyu ---
main_menu = ReplyKeyboardMarkup(
    keyboard=[
        [KeyboardButton(text="📚 Kurslar"), KeyboardButton(text="🧠 Test boshlash")],
        [KeyboardButton(text="📎 Resurslar"), KeyboardButton(text="📢 E’lonlar")],
        [KeyboardButton(text="👤 Profilim")]
    ],
    resize_keyboard=True
)

# --- Kurslar bo‘limi ---
course_buttons = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="🐍 Python asoslari", url="https://python.org")],
        [InlineKeyboardButton(text="🌐 Django Web", url="https://www.djangoproject.com/")],
        [InlineKeyboardButton(text="💻 Kompyuter savodxonligi", callback_data="cs_info")]
    ]
)

# --- Resurslar bo‘limi ---
resource_buttons = InlineKeyboardMarkup(
    inline_keyboard=[
        [InlineKeyboardButton(text="📘 Python qo‘llanma (PDF)", url="https://docs.python.org/")],
        [InlineKeyboardButton(text="📗 Office darsliklar", url="https://learn.microsoft.com/")],
        [InlineKeyboardButton(text="🔙 Ortga", callback_data="back_to_menu")]
    ]
)

# --- TEST SAVOLLAR ---
quiz_data = [
    {
        "question": "1️⃣ Python dasturlash tilini kim yaratgan?",
        "options": ["Guido van Rossum ✅", "Mark Zuckerberg", "Bill Gates"],
        "correct": "Guido van Rossum ✅"
    },
    {
        "question": "2️⃣ Python fayl kengaytmasi qaysi?",
        "options": [".txt", ".py ✅", ".html"],
        "correct": ".py ✅"
    },
    {
        "question": "3️⃣ print() funksiyasi nima qiladi?",
        "options": ["Ekranga chiqaradi ✅", "Hisoblaydi", "Yozadi"],
        "correct": "Ekranga chiqaradi ✅"
    },
    {
        "question": "4️⃣ Python’da o‘zgaruvchi e’lon qilish uchun nima ishlatiladi?",
        "options": ["int", "=", "var"],
        "correct": "="
    },
    {
        "question": "5️⃣ Quyidagilardan qaysi biri Python kutubxonasi?",
        "options": ["NumPy ✅", "Laravel", "React"],
        "correct": "NumPy ✅"
    }
]

# --- Foydalanuvchi test natijalari uchun vaqtinchalik xotira ---
user_progress = {}

# --- START komandasi ---
@dp.message(Command("start"))
async def start_command(message: types.Message):
    text = (
        f"Salom, {message.from_user.first_name}! 👋\n"
        "Men ta’lim yo‘nalishidagi yordamchi botman.\n\n"
        "Quyidagi menyudan kerakli bo‘limni tanlang 👇"
    )
    await message.answer(text, reply_markup=main_menu)

# --- Menyu tugmalar ---
@dp.message(lambda msg: msg.text == "📚 Kurslar")
async def show_courses(message: types.Message):
    await message.answer("📚 Bizda mavjud kurslar:", reply_markup=course_buttons)

@dp.message(lambda msg: msg.text == "📎 Resurslar")
async def show_resources(message: types.Message):
    await message.answer("📎 Quyidagi manbalardan foydalanishingiz mumkin:", reply_markup=resource_buttons)

@dp.message(lambda msg: msg.text == "📢 E’lonlar")
async def show_announcements(message: types.Message):
    await message.answer("📢 Hozircha yangi e’lon yo‘q.\nYaqinda yangiliklar chiqadi 😉")

@dp.message(lambda msg: msg.text == "👤 Profilim")
async def show_profile(message: types.Message):
    user = message.from_user
    text = (
        f"👤 Siz haqingizda ma’lumot:\n"
        f"Ism: {user.first_name}\n"
        f"Familiya: {user.last_name or '-'}\n"
        f"Username: @{user.username or '-'}\n"
        f"ID: {user.id}"
    )
    await message.answer(text)

# --- TEST BOSHLASH ---
@dp.message(lambda msg: msg.text == "🧠 Test boshlash")
async def start_quiz(message: types.Message):
    user_progress[message.from_user.id] = {"index": 0, "score": 0}
    await send_question(message.chat.id, message.from_user.id)

# --- Savollarni yuborish funksiyasi ---
async def send_question(chat_id, user_id):
    data = user_progress[user_id]
    index = data["index"]

    if index < len(quiz_data):
        q = quiz_data[index]
        buttons = [
            [InlineKeyboardButton(text=opt, callback_data=opt)] for opt in q["options"]
        ]
        markup = InlineKeyboardMarkup(inline_keyboard=buttons)
        await bot.send_message(chat_id, q["question"], reply_markup=markup)
    else:
        score = data["score"]
        total = len(quiz_data)
        text = f"✅ Test yakunlandi!\nSizning natijangiz: {score}/{total} ta to‘g‘ri javob 🎯"
        await bot.send_message(chat_id, text, reply_markup=main_menu)

# --- Inline javoblar ---
from aiogram import F

@dp.callback_query(lambda c: True)
async def handle_callbacks(call: types.CallbackQuery):
    user_id = call.from_user.id
    data = user_progress.get(user_id)

    # Ortga qaytish tugmasi
    if call.data == "back_to_menu":
        await call.message.answer("🏠 Bosh menyu:", reply_markup=main_menu)
        await call.answer()
        return

    # Kurs haqida ma'lumot
    if call.data == "cs_info":
        await call.message.answer("💻 Kompyuter savodxonligi kursi — ofis dasturlari, internet xavfsizligi va foydali ko‘nikmalarni o‘rganish uchun mo‘ljallangan.")
        await call.answer()
        return

    # Agar test jarayonida bo‘lsa
    if data and "index" in data:
        index = data["index"]
        question = quiz_data[index]

        if call.data == question["correct"]:
            data["score"] += 1
            await call.answer("✅ To‘g‘ri!")
        else:
            await call.answer("❌ Noto‘g‘ri!")

        data["index"] += 1
        await send_question(call.message.chat.id, user_id)

# --- Botni ishga tushirish ---
async def main():
    print("🤖 Bot ishga tushmoqda...")
    await dp.start_polling(bot)

if __name__ == "__main__":
    asyncio.run(main())
