import asyncio
import requests
import os
from dotenv import load_dotenv
from aiogram import Bot, Dispatcher, types
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup

load_dotenv()

BOT_TOKEN = os.getenv("TELEGRAM_TOKEN")
API_URL = "http://127.0.0.1:8000/analyze"

bot = Bot(token=BOT_TOKEN)
dp = Dispatcher()

class CandidateForm(StatesGroup):
    name = State()
    achievements = State()
    essay = State()


@dp.message(Command("start"))
async def cmd_start(message: types.Message, state: FSMContext):
    await message.answer(
        "Привет! Я ИИ-ассистент приемной комиссии inVision U. 🎓\n\n"
        "Давай подготовим твою заявку. Для начала, как тебя зовут?"
    )
    await state.set_state(CandidateForm.name)


@dp.message(CandidateForm.name)
async def process_name(message: types.Message, state: FSMContext):
    await state.update_data(name=message.text)

    await message.answer(
        f"Приятно познакомиться, {message.text}! 🤝\n"
        "Теперь расскажи кратко о своих главных достижениях, лидерском опыте или проектах, в которых ты участвовал."
    )
    await state.set_state(CandidateForm.achievements)


@dp.message(CandidateForm.achievements)
async def process_achievements(message: types.Message, state: FSMContext):
    await state.update_data(achievements=message.text)

    await message.answer(
        "Супер! И последний шаг: отправь мне свое мотивационное эссе (почему ты хочешь учиться в inVision U и какие у тебя цели)."
    )
    await state.set_state(CandidateForm.essay)


@dp.message(CandidateForm.essay)
async def process_essay(message: types.Message, state: FSMContext):
    await message.answer("Анализирую твою заявку... ⏳ Это займет несколько секунд.")

    user_data = await state.get_data()

    full_text = f"Имя: {user_data['name']}\nОпыт и проекты: {user_data['achievements']}\nЭссе: {message.text}"

    payload = {
        "candidate_id": str(message.from_user.id),
        "essay_text": full_text
    }

    try:
        response = requests.post(API_URL, json=payload)
        data = response.json()

        reply = (
            f"✅ Анализ завершен!\n\n"
            f"Твои сильные стороны, которые выделила система:\n"
        )

        for s in data.get('strengths', []):
            reply += f"🔹 {s}\n"

        reply += "\nТвоя заявка успешно передана комиссии inVision U!"

        await message.answer(reply)

    except Exception as e:
        await message.answer("Произошла ошибка при связи с сервером комиссии. Убедись, что бэкенд запущен.")
        print(f"Ошибка API: {e}")

    await state.clear()


async def main():
    await dp.start_polling(bot)


if __name__ == "__main__":
    asyncio.run(main())