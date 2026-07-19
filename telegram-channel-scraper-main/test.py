import logging
from telegram import *
from telegram.ext import *

logging.basicConfig(
    format="%(asctime)s - %(name)s - %(levelname)s - %(message)s", level=logging.INFO
)
logging.getLogger("httpx").setLevel(logging.WARNING)
logger = logging.getLogger(__name__)

options = [['never', 'sometimes', 'mostly', 'always'],
           ['никогда', 'иногда', 'большую часть времени', 'почти каждый день'],
           ['ніколи', 'інколи', 'більшу частину часу', 'майже кожен день']]

command_option = [['previous', 'back to start'],
                  ['назад', 'сначала'],
                  ['назад', 'спочатку']]


farewell_option=["Congratulations! You've completed the survey. \nYour score is ",
                "Поздравляю! Вы закончили опрос. \nВаш счёт ",
                "Вітаю! Ви закінчили опитування. \nВаш рахунок "]
admin_password = '12345'  # Set your desired admin password

language = {'EN': 0, 'RU': 1, 'UA': 2}
language_option = 2

anxiety_diagnosis = []
depresion_diagnosis = []


current_question_index = -1
current_quiz_questions = []
points = []
admin_password_entry = False
entered_password = ""  # Variable to store the entered password

quiz_results = {
    'AD': [],
    'DD': []
}


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    user = update.message.from_user
    logger.info("User %s started the conversation.", user.first_name)

    lang_keyboard = [
        [
            InlineKeyboardButton("EN", callback_data="EN"),
            InlineKeyboardButton("RU", callback_data="RU"),
            InlineKeyboardButton("UA", callback_data="UA"),
        ],
    ]

    lang_markup = InlineKeyboardMarkup(lang_keyboard)

    await update.message.reply_text('.', reply_markup=lang_markup)

    return


async def choose_test(update: Update, context: ContextTypes.DEFAULT_TYPE):

    query = update.callback_query
    await query.answer()
    ad = ""
    dd = ""

    if language_option == 0:
        ad = "anxiety diagnosis"
        dd = "depression diagnosis"
    elif language_option == 1:
        ad = "диагностика тревожности"
        dd = "диагностика депресии"
    else:
        ad = "діагностика тривожності"
        dd = "діагностика депресії"

    keyboard = [
        [
            InlineKeyboardButton(ad, callback_data="AD"),
        ],
        [
            InlineKeyboardButton(dd, callback_data="DD"),
        ],
    ]

    rep_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text(text="Test: ",
                                  reply_markup=rep_markup)

    return


def send_question(update: Update, context: ContextTypes.DEFAULT_TYPE):
    question_data = current_quiz_questions[current_question_index]
    keyboard = []

    global options
    #cur_options = question_data["options"]
    cur_options = options[language_option]
    keyboard = [
        [
            InlineKeyboardButton(cur_options[0], callback_data=options[0][0]),
            InlineKeyboardButton(cur_options[1], callback_data=options[0][1]),
        ],
        [
            InlineKeyboardButton(cur_options[2], callback_data=options[0][2]),
            InlineKeyboardButton(cur_options[3], callback_data=options[0][3]),
        ],
        [
            InlineKeyboardButton(
                command_option[language_option][0], callback_data="previous"),
        ],
        [
            InlineKeyboardButton(
                command_option[language_option][1], callback_data="back to start"),
        ]
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    return reply_markup


async def quiz(update: Update, context: ContextTypes.DEFAULT_TYPE) -> int:
    global current_quiz_questions
    query = update.callback_query
    await query.answer()

    if current_question_index < len(current_quiz_questions):
        await query.edit_message_text(text=current_quiz_questions[current_question_index]['question'],
                                      reply_markup=send_question(update, context))
    else:
        await query.edit_message_text(text="Quiz completed. No more questions.")

    return


async def button(update: Update, context: CallbackContext) -> None:
    query = update.callback_query
    await query.answer()
    user_answer = query.data

    global current_quiz_questions
    global current_question_index
    global admin_password_entry
    global entered_password
    global language_option

    if user_answer == "DD":
        current_quiz_questions = depresion_diagnosis[language_option]
        current_question_index = 0
        await quiz(update, context)
    elif user_answer == "AD":
        current_quiz_questions = anxiety_diagnosis[language_option]
        current_question_index = 0
        await quiz(update, context)
    elif user_answer == "EN" or user_answer == "RU" or user_answer == "UA":
        language_option = language[user_answer]
        await choose_test(update, context)
    else:
        if current_question_index == -1:
            await query.edit_message_text(text="You are not authorized as an admin.")
        else:
            # Process regular quiz questions
            await process_quiz_question(update, context, user_answer)


async def process_quiz_question(update: Update, context: CallbackContext, user_answer: str) -> None:
    global current_quiz_questions
    global current_question_index
    global points

    # Store quiz results for each category
    if current_quiz_questions == anxiety_diagnosis[language_option]:
        if  user_answer==options[0][0] or  user_answer==options[0][1] or user_answer==options[0][2] or user_answer==options[0][3]:
            quiz_results['AD'].append(user_answer)
    elif current_quiz_questions == depresion_diagnosis[language_option]:
         if  user_answer==options[0][0] or  user_answer==options[0][1] or user_answer==options[0][2] or user_answer==options[0][3]:
            quiz_results['DD'].append(user_answer)

    if user_answer in options[0]:
        if user_answer == options[0][0]:
            points.append(0)  # Assign score based on the user's choice
        elif user_answer == options[0][1]:
            points.append(1)
        elif user_answer == options[0][2]:
            points.append(2)
        elif user_answer == options[0][3]:
            points.append(3)

    elif user_answer == "previous":
        if current_question_index == 0:
            return
        else:
            current_question_index -= 1
            points.pop()  # Remove the score of the previous question
            await quiz(update, context)
            return

    elif user_answer == "back to start":
        current_question_index = len(current_quiz_questions)

    # Move to the next question
    current_question_index += 1
    if current_question_index < len(current_quiz_questions):
        await quiz(update, context)
    else:
        text = farewell_option[language_option]
        await context.bot.send_message(chat_id=update.effective_chat.id,
                                       text=text + str(sum(points)))
        await end(update, context)
        current_question_index = -1
        points.clear()


"""async def send_quiz_results(update: Update, context: CallbackContext) -> None:
    global admin_request
    admin_request = True

    ad_results = quiz_results['AD']
    dd_results = quiz_results['DD']

    chat_id = update.effective_chat.id
    user_name = update.message.from_user.first_name.encode('utf-16').decode('utf-16')
"""


async def write_quiz_results_to_file(update: Update, context: CallbackContext, diagnosis: str) -> None:
    if diagnosis == 'AD':
        results = quiz_results['AD']
        questions = anxiety_diagnosis[language_option]
    elif diagnosis == 'DD':
        results = quiz_results['DD']
        questions = depresion_diagnosis[language_option]
    else:
        return  # Invalid diagnosis type

    # Extract user name
    user_name = update.effective_user.first_name.encode(
        'utf-16').decode('utf-16')

    try:
        with open("results.txt", "a") as file:
            file.write(f"\nUser: {user_name}\n")
            file.write(f"{diagnosis} Results:\n")
            file.write(f"Total points: {sum(points)}\n")
            for i, question in enumerate(questions):
                file.write(f"{question['question']}: {results[i]}\n")
        await update.message.reply_text(f"Quiz results for {diagnosis} have been stored in results.txt")
    except Exception as e:
        logger.error(f"An error occurred while writing quiz results: {str(e)}")


async def admin_command(update: Update, context: CallbackContext) -> None:
    # Prompt the user to enter the admin password
    await update.message.reply_text("Please enter the admin password.")


async def handle_admin_password(update: Update, context: CallbackContext) -> None:
    # Extract the entered password
    entered_password = update.message.text

    if entered_password == admin_password:
        # Correct password entered, send the results file to the admin
        try:
            with open("results.txt", "rb") as file:
                await update.message.reply_document(document=file)
        except Exception as e:
            logger.error(
                f"An error occurred while sending the results file to the admin: {str(e)}")
    else:
        # Incorrect password entered, inform the user
        await update.message.reply_text("Incorrect password. Access denied.")


async def end(update: Update, context: CallbackContext) -> int:
    query = update.callback_query
    await query.answer()
    await query.edit_message_text(text="See you next time!")

    # Determine which diagnosis to write results for
    if current_quiz_questions == anxiety_diagnosis[language_option]:
        await write_quiz_results_to_file(update, context, 'AD')
    elif current_quiz_questions == depresion_diagnosis[language_option]:
        await write_quiz_results_to_file(update, context, 'DD')
    else:
        logger.error("Invalid quiz type")

    return ConversationHandler.END


async def help_command(update: Update, context: CallbackContext) -> None:
    await update.message.reply_text("Use /start to test this bot.")


def main() -> None:
    global anxiety_diagnosis
    global depresion_diagnosis

    anxiety_diagnosis = [[
        {"question": "Nervousness, restlessness, or feeling like you are on the verge of a breakdown",
            "options": options[0]},
        {"question": "Constant anxiety, “worries” that you are unable to stop or control",
            "options": options[0]},
        {"question": "Excessive anxiety, worries about various matters",
            "options": options[0]},
        {"question": "It's hard to relax", "options": options[0]},
        {"question": "You were so restless that it was even difficult to sit still",
            "options": options[0]},
        {"question": "Increased irritability", "options": options[0]},
        {"question": "A feeling (fear) that something terrible is going to happen",
         "options": options[0]}
    ],
        [
        {"question": "Нервозность, беспокойство или ощущение, что Вы – на грани срыва",
            "options": options[1]},
        {"question": "Постоянное волнение, «переживания», которые Вы не в состоянии прекратить или контролировать", "options": options},
        {"question": "Чрезмерное беспокойство, переживания по поводу различных дел",
            "options": options[1]},
        {"question": "Трудно расслабиться", "options": options[1]},
        {"question": "Вы были настолько неспокойны, что было даже трудно усидеть на месте",
            "options": options[1]},
        {"question": "Повышенная раздражительность", "options": options[1]},
        {"question": "Ощущение (страх), что должно случиться что-то ужасное",
         "options": options[1]}
    ],
        [
        {"question": "Нервовість, занепокоєння чи відчуття, що Ви – на межі зриву",
            "options": options[2]},
        {"question": "Постійне хвилювання, «переживання», які Ви не в змозі припинити чи контролювати", "options": options},
        {"question": "Надмірне занепокоєння, переживання з приводу різних справ",
            "options": options[2]},
        {"question": "Важко розслабитись", "options": options[2]},
        {"question": "Ви були настільки неспокійні, що було навіть важко всидіти на місці",
            "options": options[2]},
        {"question": "Підвищена дратівливість", "options": options[2]},
        {"question": "Відчуття (страх), що має статися щось жахливе",
         "options": options[2]}
    ]]

    depresion_diagnosis = [[
        {"question": "Decreased interest or feeling of pleasure in doing things",
            "options": options[0]},
        {"question": "Low mood, feeling depressed or hopeless",
            "options": options[0]},
        {"question": "Difficulty falling asleep, shallow sleep or vice versa, excessive sleepiness",
            "options": options[0]},
        {"question": "Feeling tired or low energy", "options": options[0]},
        {"question": "Poor appetite or overeating", "options": options[0]},
        {"question": "Negative beliefs about yourself: for example, that you are unsuccessful in life, or that you have let someone down",
            "options": options[0]},
        {"question": "Difficulty concentrating, for example when reading or watching TV, or at work",
            "options": options[0]},
        {"question": "Slowness of movement and speech, which is noticed by others. Or vice versa - excessive and unusual fussiness and activity",
            "options": options[0]},
        {"question": "Thoughts about how it would be better if you didn't exist at all or about doing something bad to yourself",
            "options": options[0]},
    ],
        [
        {"question": "Снижение интереса или ощущения удовольствия при выполнении своих дел",
            "options": options[1]},
        {"question": "Плохое настроение, чувство подавленности или безнадежности",
            "options": options[1]},
        {"question": "Трудности с засыпанием, поверхностный сон или наоборот, чрезмерная сонливость",
            "options": options[1]},
        {"question": "Ощущение усталости или пониженной энергии",
            "options": options[1]},
        {"question": "Плохой аппетит или переедание", "options": options[1]},
        {"question": "Негативные представления о себе: например, что у Вас ничего не получается в жизни, или Вы подвели кого-то",
            "options": options[1]},
        {"question": "Трудности с концентрацией внимания, например, при чтении или просмотре телепередач, или на работе",
            "options": options[1]},
        {"question": "Замедленность движений и речи, которую замечают окружающие. Или наоборот - чрезмерная и не свойственная Вам суетливость и активность",
            "options": options[1]},
        {"question": "Мысли о том, что было бы лучше, если бы Вас не было вообще или о том, чтобы сделать с собой что-то плохое",
            "options": options[1]},
    ],
        [
        {"question": "Зниження інтересу чи відчуття задоволення під час виконання своїх справ",
            "options": options[2]},
        {"question": "Поганий настрій, почуття пригніченості чи безнадійності",
            "options": options[2]},
        {"question": "Труднощі із засипанням, поверхневий сон чи навпаки, надмірна сонливість",
            "options": options[2]},
        {"question": "Відчуття втоми чи зниженої енергії",
            "options": options[2]},
        {"question": "Поганий апетит чи переїдання", "options": options[2]},
        {"question": "Негативні уявлення про себе: наприклад, що у Вас нічого не виходить у житті, або Ви підвели когось",
            "options": options[2]},
        {"question": "Труднощі з концентрацією уваги, наприклад, при читанні чи перегляді телепередач, або на роботі",
            "options": options[2]},
        {"question": "Уповільненість рухів та мови, яку помічають оточуючі. Або навпаки - надмірна і не властива Вам метушливість та активність",
            "options": options[2]},
        {"question": "Думки про те, що було б краще, якби Вас не було взагалі або про те, щоб зробити із собою щось погане",
            "options": options[2]},
    ]]

    application = Application.builder().token(
        "6940137380:AAHNiSIk_Sb5YW9T3LmrqoXLjFVpAPIkGXM").build()

    application.add_handler(CommandHandler("start", start))
    application.add_handler(CommandHandler("help", help_command))
    application.add_handler(CommandHandler("admin", admin_command))

    # Add the message handler to handle admin password entry
    application.add_handler(MessageHandler(
        filters.TEXT & ~filters.COMMAND, handle_admin_password))

    application.add_handler(CallbackQueryHandler(button))

    application.run_polling(allowed_updates=Update.ALL_TYPES)


if __name__ == "__main__":
    main()
