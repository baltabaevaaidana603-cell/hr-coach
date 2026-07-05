from aiogram.types import InlineKeyboardButton, InlineKeyboardMarkup

START_SIMULATION = "start_simulation"
NEXT_QUESTION = "next_question"
FINISH_SESSION = "finish_session"
RETRY_ANALYSIS = "retry_analysis"


def start_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Start simulation", callback_data=START_SIMULATION)],
        ]
    )


def after_feedback_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [
                InlineKeyboardButton(text="Next question", callback_data=NEXT_QUESTION),
                InlineKeyboardButton(text="Finish session", callback_data=FINISH_SESSION),
            ],
        ]
    )


def retry_keyboard() -> InlineKeyboardMarkup:
    return InlineKeyboardMarkup(
        inline_keyboard=[
            [InlineKeyboardButton(text="Try again", callback_data=RETRY_ANALYSIS)],
            [InlineKeyboardButton(text="Finish session", callback_data=FINISH_SESSION)],
        ]
    )
