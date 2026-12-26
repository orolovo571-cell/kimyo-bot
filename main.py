import os
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler, ContextTypes
from quizzes import QUIZZES

# Render.com dagi Environment Variables ga BOT_TOKEN qo'shing
# (yoki shu yerga qo'shtirnoq ichida yangi tokeningizni yozing)
BOT_TOKEN = os.getenv("BOT_TOKEN", "SHU_YERGA_BOT_TOKENINGIZNI_QOYING")


async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data['current_q'] = 0
    context.user_data['score'] = 0
    await update.message.reply_text(
        "Assalomu alaykum! Kimyo fanidan testga xush kelibsiz.\n"
        f"Jami savollar soni: {len(QUIZZES)} ta. Omad!"
    )
    await send_question(update.message, context)


async def send_question(message, context: ContextTypes.DEFAULT_TYPE):
    q_index = context.user_data.get('current_q', 0)

    if q_index >= len(QUIZZES):
        score = context.user_data.get('score', 0)
        await message.reply_text(
            f"🎉 Test tugadi!\n\n"
            f"Sizning natijangiz: <b>{score} / {len(QUIZZES)}</b>\n"
            f"Qayta boshlash uchun /start bosing.",
            parse_mode='HTML'
        )
        return

    q = QUIZZES[q_index]
    keyboard = [
        [InlineKeyboardButton(opt, callback_data=str(i))]
        for i, opt in enumerate(q['options'])
    ]

    reply_markup = InlineKeyboardMarkup(keyboard)
    await message.reply_text(
        f"<b>{q_index + 1}-savol ({len(QUIZZES)} tadan):</b>\n\n{q['question']}",
        reply_markup=reply_markup,
        parse_mode='HTML'
    )


async def handle_answer(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    q_index = context.user_data.get('current_q', 0)
    if q_index >= len(QUIZZES):
        return

    user_choice = int(query.data)
    q = QUIZZES[q_index]
    correct_id = q['correct_id']
    correct_text = q['options'][correct_id]
    explanation = q.get('explanation', '')

    if user_choice == correct_id:
        context.user_data['score'] = context.user_data.get('score', 0) + 1
        result_text = (
            f"✅ <b>To'g'ri!</b>\n\n"
            f"Savol: {q['question']}\n"
            f"Sizning javobingiz: {q['options'][user_choice]}\n"
            f"💡 <i>{explanation}</i>"
        )
    else:
        result_text = (
            f"❌ <b>Noto'g'ri!</b>\n\n"
            f"Savol: {q['question']}\n"
            f"Sizning javobingiz: {q['options'][user_choice]}\n"
            f"To'g'ri javob: <b>{correct_text}</b>\n"
            f"💡 <i>{explanation}</i>"
        )

    await query.edit_message_text(result_text, parse_mode='HTML')

    context.user_data['current_q'] = q_index + 1
    await send_question(query.message, context)


def main():
    app = ApplicationBuilder().token(BOT_TOKEN).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(handle_answer))
    print("Bot ishga tushdi...")
    app.run_polling()


if __name__ == '__main__':
    main()
