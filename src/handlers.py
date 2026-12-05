from aiogram import F, Router
from aiogram.filters import Command
from aiogram.types import Message, CallbackQuery
from aiogram.fsm.state import State, StatesGroup
from aiogram.fsm.context import FSMContext

from src.keyboards import inline_btn

router_main = Router()

users_data = {}


class Register(StatesGroup):
    name = State()
    age = State()
    confirm = State()


@router_main.message(Command("start"))
async def start_handler(message: Message):
    await message.answer(f"Привет, {message.from_user.first_name}!")


@router_main.message(Command("help"))
async def help_handler(message: Message):
    await message.answer(
        "/start - Запустить бота\n"
        "/help - Список команд\n"
        "/register - Зарегистрироваться\n"
        "/profile - Посмотреть профиль"
    )


@router_main.message(Command("register"))
async def register_handler(message: Message, state: FSMContext):
    await state.clear()
    await message.answer("Шаг 1: Введите ваше имя:")
    await state.set_state(Register.name)


@router_main.message(Command("profile"))
async def profile_handler(message: Message):
    user_id = message.from_user.id

    if user_id in users_data:
        user = users_data[user_id]

        await message.answer(
            f"Ваши данные:\n" f"Имя — {user['name']}\n" f"Возраст — {user['age']}"
        )
    else:
        await message.answer(
            "Вы не зарегистрированы. Напишите /register, чтобы пройти регистрацию."
        )


@router_main.message(Register.name, F.text)
async def name_handler(message: Message, state: FSMContext):
    await state.update_data(name=message.text)
    await message.answer("Шаг 2: Введите ваш возраст:")
    await state.set_state(Register.age)


@router_main.message(Register.age, F.text)
async def age_handler(message: Message, state: FSMContext):
    try:
        age = int(message.text)
    except ValueError:
        await message.answer("Это не число! Пожалуйста, введите возраст цифрами:")
        return

    if age <= 0:
        await message.answer("Возраст должен быть больше нуля!")
        return

    elif age > 100:
        await message.answer("Возраст не должен быть больше 100!")
        return

    await state.update_data(age=age)

    data = await state.get_data()

    await message.answer(
        f"Проверьте ваши данные:\n"
        f"Имя — {data['name']}\n"
        f"Возраст — {data['age']}",
        reply_markup=inline_btn,
    )

    await state.set_state(Register.confirm)


@router_main.callback_query(Register.confirm, F.data == "confirm_reg")
async def confirm_handler(callback: CallbackQuery, state: FSMContext):
    data = await state.get_data()
    user_id = callback.from_user.id

    users_data[user_id] = data

    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Регистрация завершена!")
    await state.clear()
    await callback.answer()


@router_main.callback_query(Register.confirm, F.data == "restart_reg")
async def restart_handler(callback: CallbackQuery, state: FSMContext):
    await state.clear()
    await callback.message.edit_reply_markup(reply_markup=None)
    await callback.message.answer("Начнем заново. Шаг 1: Введите ваше имя:")
    await state.set_state(Register.name)
    await callback.answer()
