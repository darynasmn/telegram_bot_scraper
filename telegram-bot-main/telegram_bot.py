#!/usr/bin/env python
# pylint: disable=unused-argument
# This program is dedicated to the public domain under the CC0 license.

#!/usr/bin/env python
# pylint: disable=unused-argument
# This program is dedicated to the public domain under the CC0 license.

"""Simple inline keyboard bot with multiple CallbackQueryHandlers.

This Bot uses the Application class to handle the bot.
First, a few callback functions are defined as callback query handler. Then, those functions are
passed to the Application and registered at their respective places.
Then, the bot is started and runs until we press Ctrl-C on the command line.
Usage:
Example of a bot that uses inline keyboard that has multiple CallbackQueryHandlers arranged in a
ConversationHandler.
Send /start to initiate the conversation.
Press Ctrl-C on the command line to stop the bot.
"""
import logging

from telegram import InlineKeyboardButton, InlineKeyboardMarkup, Update
from telegram.ext import (
    Application,
    CallbackQueryHandler,
    CommandHandler,
    ContextTypes,
    ConversationHandler,
)

# Enable logging
logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
# set higher logging level for httpx to avoid all GET and POST requests being logged
logging.getLogger("httpx").setLevel(logging.WARNING)

logger = logging.getLogger(__name__)

options = ['never', 'sometimes', 'mostly', 'always']

# Define a list of questions and their correct answers along with multiple choice options
anxiety_diagnosis = [
    {"question": "What is the capital of France?", "options": options},
    {"question": "What is the largest mammal?", "options": options},
    {"question": "What is the chemical symbol for water?", "options": options}
]

depresion_diagnosis = [
    {"question": "Markian lox", "options": options},
    {"question": "When Markian will do this task?", "options": options},
    {"question": "Do we love Markian?", "options": options}
]

current_question_index = -1
current_quiz_questions=[]
points = []


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send message on `/start`."""

    # Get user that sent /start and log his name
    user = update.message.from_user
    logger.info("User %s started the conversation.", user.first_name)

    keyboard = [
        [
            InlineKeyboardButton("anxiety diagnosis", callback_data="AD"),
        ],
        [
            InlineKeyboardButton("depression diagnosis", callback_data="DD"),
        ],
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("Choose diagnosis", reply_markup=reply_markup)



def send_question():

    question_data = current_quiz_questions[current_question_index]
    keyboard = []
    options = question_data["options"]

    # create buttons for the question
    keyboard = [
        [
            InlineKeyboardButton(options[0], callback_data=options[0]),
            InlineKeyboardButton(options[1], callback_data=options[1]),
        ],
        [
            InlineKeyboardButton(options[2], callback_data=options[2]),
            InlineKeyboardButton(options[3], callback_data=options[3]),
        ],
        [
            InlineKeyboardButton("previous", callback_data="previous"),
        ],
        [
            InlineKeyboardButton(
                "back to start", callback_data="back to start"),
        ]
    ]

    # Send message with text and appended InlineKeyboard

    reply_markup = InlineKeyboardMarkup(keyboard)
    return reply_markup


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Send message on `/quiz`."""

    query = update.callback_query
    # CallbackQueries need to be answered, even if no notification to the user is needed
    # Some clients may have trouble otherwise. See https://core.telegram.org/bots/api#callbackquery
    await query.answer()

    reply_markup = send_question()

    #await update.message.reply_text(question_data["question"], reply_markup=reply_markup)
    await query.edit_message_text(text=current_quiz_questions[current_question_index]['question'], reply_markup=reply_markup)
    #await context.bot.send_message(chat_id=update.effective_chat.id, text=quiz_questions[current_question_index]['question'], reply_markup=reply_markup)
    return


async def button(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Parses the CallbackQuery and updates the message text."""
    query = update.callback_query
    # CallbackQueries need to be answered, even if no notification to the user is needed
    # Some clients may have trouble otherwise. See https://core.telegram.org/bots/api#callbackquery
    await query.answer()

    user_answer = query.data

    global current_quiz_questions
    if user_answer == "AD":
        current_quiz_questions = anxiety_diagnosis
    if  user_answer == "DD":
        current_quiz_questions = depresion_diagnosis


    global current_question_index
    global options
    global points
    question_data = current_quiz_questions[current_question_index]
    

    # evaluate the score that user got
    if user_answer == options[0]:
        points.append(0)
    elif user_answer == options[1]:
        points.append(1)
    elif user_answer == options[2]:
        points.append(2)
    elif user_answer == options[3]:
        points.append(3)
    elif user_answer == "previous":
        if current_question_index==0:
             await context.bot.send_message(chat_id=update.effective_chat.id, text=f"It is first question!")
             return
        else:
            current_question_index -= 1
            points.pop()
            await quiz(update, context)
            return

    elif user_answer == "back to start":
        current_question_index = len(current_quiz_questions)


    # check whether there are more questions
    current_question_index += 1
    if current_question_index < len(current_quiz_questions):
        await quiz(update, context)
    else:
        await context.bot.send_message(chat_id=update.effective_chat.id, text=f"Congratulations! You've completed the quiz. \n Your score is {sum(points)}!")
        await end(update, context)
        current_question_index = -1
        points.clear()

    # await query.edit_message_text(text=f"Selected option: {query.data}")


async def end(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    """Returns `ConversationHandler.END`, which tells the
    ConversationHandler that the conversation is over.
    """
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(text="See you next time!")
    return ConversationHandler.END


async def help_command(update: Update, context: ContextTypes.DEFAULT_TYPE) -> None:
    """Displays info on how to use the bot."""
    await update.message.reply_text("Use /start to test this bot.")


def main() -> None:
    """Run the bot."""
    # Create the Application and pass it your bot's token.
    application = Application.builder().token(
        "6940137380:AAHNiSIk_Sb5YW9T3LmrqoXLjFVpAPIkGXM").build()

    application.add_handler(CommandHandler("start", start))

    application.add_handler(CommandHandler("help", help_command))
    #application.add_handler(CommandHandler("quiz", quiz))
    application.add_handler(CallbackQueryHandler(button))
    application.add_handler(CallbackQueryHandler(end))

    # Run the bot until the user presses Ctrl-C
    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
