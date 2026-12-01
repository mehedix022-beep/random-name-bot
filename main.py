
import os
import logging
from faker import Faker
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    ContextTypes
)

logging.basicConfig(level=logging.INFO)

TOKEN = os.getenv("BOT_TOKEN")
BASE_URL = os.getenv("RENDER_EXTERNAL_URL")

COUNTRIES = {
    "USA 🇺🇸": "en_US",
    "UK 🇬🇧": "en_GB",
    "Canada 🇨🇦": "en_CA",
    "Australia 🇦🇺": "en_AU",
    "France 🇫🇷": "fr_FR",
    "Poland 🇵🇱": "pl_PL",
    "Germany 🇩🇪": "de_DE",
    "Italy 🇮🇹": "it_IT",
    "Spain 🇪🇸": "es_ES",
    "Netherlands 🇳🇱": "nl_NL",
    "Ireland 🇮🇪": "en_IE",
    "New Zealand 🇳🇿": "en_NZ",
}

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"country:{name}")]
        for name in COUNTRIES
    ]

    await update.message.reply_text(
        "🌍 RANDOM NAME GENERATOR\n\n"
        "Select your country:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

async def button_handler(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    data = query.data

    if data.startswith("country:"):
        country = data.split(":", 1)[1]
        context.user_data["country"] = country

        keyboard = [
            [
                InlineKeyboardButton("👨 Male", callback_data="gender:male"),
                InlineKeyboardButton("👩 Female", callback_data="gender:female")
            ],
            [InlineKeyboardButton("⬅️ Back", callback_data="back")]
        ]

        await query.edit_message_text(
            f"🌍 Country: {country}\n\nSelect gender:",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data.startswith("gender:"):
        gender = data.split(":")[1]
        context.user_data["gender"] = gender

        keyboard = [
            [InlineKeyboardButton("🎲 Generate Name", callback_data="generate")],
            [InlineKeyboardButton("⬅️ Change Country", callback_data="back")]
        ]

        await query.edit_message_text(
            f"Country: {context.user_data['country']}\n"
            f"Gender: {gender.title()}\n\n"
            "Press Generate to get one random name.",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "generate":
        country = context.user_data.get("country")
        gender = context.user_data.get("gender")

        if not country or not gender:
            await query.edit_message_text("Please use /start first.")
            return

        fake = Faker(COUNTRIES[country])

        try:
            if gender == "male":
                first = fake.first_name_male()
            else:
                first = fake.first_name_female()
        except AttributeError:
            first = fake.first_name()

        last = fake.last_name()
        full_name = f"{first} {last}"

        keyboard = [
            [InlineKeyboardButton("🎲 Generate Another", callback_data="generate")],
            [InlineKeyboardButton("🌍 Change Country", callback_data="back")]
        ]

        await query.edit_message_text(
            f"🌍 {country}\n"
            f"👤 {gender.title()}\n\n"
            f"✨ YOUR RANDOM NAME ✨\n\n"
            f"<b>{full_name}</b>",
            parse_mode="HTML",
            reply_markup=InlineKeyboardMarkup(keyboard)
        )

    elif data == "back":
        await start_callback(query)

async def start_callback(query):
    keyboard = [
        [InlineKeyboardButton(name, callback_data=f"country:{name}")]
        for name in COUNTRIES
    ]
    await query.edit_message_text(
        "🌍 Select your country:",
        reply_markup=InlineKeyboardMarkup(keyboard)
    )

def main():
    if not TOKEN or not BASE_URL:
        raise ValueError("BOT_TOKEN and RENDER_EXTERNAL_URL are required.")

    app = Application.builder().token(TOKEN).build()

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(button_handler))

    app.run_webhook(
        listen="0.0.0.0",
        port=int(os.environ.get("PORT", 10000)),
        url_path="telegram",
        webhook_url=f"{BASE_URL}/telegram",
        secret_token=os.getenv("WEBHOOK_SECRET")
    )

if __name__ == "__main__":
    main()
