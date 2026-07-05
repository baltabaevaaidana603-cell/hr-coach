from aiogram import Router
from aiogram.filters import Command
from aiogram.fsm.context import FSMContext
from aiogram.types import Message

from bot.keyboards.inline import start_keyboard

router = Router()

WELCOME_TEXT = (
    "👋 Welcome to **HR AI-Screener**!\n\n"
    "I'm your AI interview coach, designed to help you prepare for behavioral "
    "interviews at international companies like Coca-Cola, Unilever, or P&G.\n\n"
    "**How it works:**\n"
    "1. I'll ask you a classic HR behavioral question in English.\n"
    "2. You type your answer in the chat.\n"
    "3. I'll analyze your response using the **STAR method** and give you feedback.\n\n"
    "**What is STAR?**\n"
    "• **S**ituation — set the context\n"
    "• **T**ask — describe your responsibility\n"
    "• **A**ction — explain what *you* did\n"
    "• **R**esult — share the outcome or learning\n\n"
    "Ready to practice? Tap the button below to start your first simulation!"
)


@router.message(Command("start"))
async def cmd_start(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(WELCOME_TEXT, reply_markup=start_keyboard(), parse_mode="Markdown")


@router.message(Command("cancel"))
async def cmd_cancel(message: Message, state: FSMContext) -> None:
    await state.clear()
    await message.answer(
        "Session cancelled. Send /start whenever you're ready to practice again.",
        reply_markup=start_keyboard(),
    )
