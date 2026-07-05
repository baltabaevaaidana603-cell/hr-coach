import logging
import random

from aiogram import F, Router
from aiogram.enums import ChatAction
from aiogram.fsm.context import FSMContext
from aiogram.fsm.state import State, StatesGroup
from aiogram.types import CallbackQuery, Message

from bot.config import Settings
from bot.data.questions import HR_QUESTIONS
from bot.keyboards.inline import (
    FINISH_SESSION,
    NEXT_QUESTION,
    RETRY_ANALYSIS,
    START_SIMULATION,
    after_feedback_keyboard,
    retry_keyboard,
    start_keyboard,
)
from bot.services.ai_analyzer import analyze_star_answer

logger = logging.getLogger(__name__)
router = Router()


class InterviewStates(StatesGroup):
    waiting_for_answer = State()


async def _pick_question(state: FSMContext) -> str:
    data = await state.get_data()
    used: list[str] = data.get("used_questions", [])

    available = [q for q in HR_QUESTIONS if q not in used]
    if not available:
        used = []
        available = HR_QUESTIONS.copy()

    question = random.choice(available)
    used.append(question)
    await state.update_data(used_questions=used, current_question=question)
    return question


async def _send_question(message: Message, state: FSMContext) -> None:
    question = await _pick_question(state)
    await state.set_state(InterviewStates.waiting_for_answer)
    await message.answer(
        f"📝 **Interview Question:**\n\n{question}\n\n"
        "Type your answer below. Take your time — aim for a structured STAR response.",
        parse_mode="Markdown",
    )


@router.callback_query(F.data == START_SIMULATION)
async def on_start_simulation(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    await state.update_data(used_questions=[])
    if callback.message:
        await _send_question(callback.message, state)


@router.callback_query(F.data == NEXT_QUESTION)
async def on_next_question(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    if callback.message:
        await _send_question(callback.message, state)


@router.callback_query(F.data == FINISH_SESSION)
async def on_finish_session(callback: CallbackQuery, state: FSMContext) -> None:
    await callback.answer()
    await state.clear()
    if callback.message:
        await callback.message.answer(
            "✅ Great work today! Consistent practice with STAR will make your answers "
            "clearer and more compelling.\n\n"
            "Send /start whenever you want to run another simulation.",
            reply_markup=start_keyboard(),
        )


@router.callback_query(F.data == RETRY_ANALYSIS)
async def on_retry_analysis(
    callback: CallbackQuery, state: FSMContext, settings: Settings
) -> None:
    await callback.answer()
    data = await state.get_data()
    last_answer = data.get("last_answer")
    if not callback.message:
        return
    if not last_answer:
        await callback.message.answer("No previous answer found. Send /start to begin.")
        return
    await _process_answer(callback.message, state, last_answer, settings)


@router.message(InterviewStates.waiting_for_answer, F.text)
async def on_user_answer(message: Message, state: FSMContext, settings: Settings) -> None:
    answer = (message.text or "").strip()

    if len(answer) < settings.min_answer_length:
        await message.answer(
            f"Your answer seems too short (minimum {settings.min_answer_length} characters). "
            "Please provide a more detailed STAR response."
        )
        return

    if len(answer) > settings.max_answer_length:
        await message.answer(
            f"Your answer is too long (maximum {settings.max_answer_length} characters). "
            "Please shorten it and try again."
        )
        return

    await state.update_data(last_answer=answer)
    await _process_answer(message, state, answer, settings)


async def _process_answer(
    message: Message, state: FSMContext, answer: str, settings: Settings
) -> None:
    data = await state.get_data()
    question = data.get("current_question")
    if not question:
        await message.answer("Something went wrong. Send /start to begin again.")
        await state.clear()
        return

    await message.bot.send_chat_action(chat_id=message.chat.id, action=ChatAction.TYPING)
    status_msg = await message.answer("⏳ Analyzing your answer…")

    try:
        feedback = await analyze_star_answer(settings, question, answer)
    except ValueError as exc:
        logger.error("Configuration error: %s", exc)
        await status_msg.edit_text(
            "⚠️ AI service is not configured. Please contact the bot administrator.",
            reply_markup=retry_keyboard(),
        )
        return
    except Exception:
        logger.exception("AI analysis failed")
        await status_msg.edit_text(
            "⚠️ Something went wrong while analyzing your answer. Please try again.",
            reply_markup=retry_keyboard(),
        )
        return

    await status_msg.edit_text(
        f"📊 **Feedback:**\n\n{feedback}",
        parse_mode="Markdown",
        reply_markup=after_feedback_keyboard(),
    )


@router.message(InterviewStates.waiting_for_answer)
async def on_non_text_answer(message: Message) -> None:
    await message.answer("Please send your answer as a text message.")
