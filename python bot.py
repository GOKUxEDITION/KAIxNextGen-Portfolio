import logging
from telegram import (
    Update,
    InlineKeyboardButton,
    InlineKeyboardMarkup
)
from telegram.ext import (
    Application,
    CommandHandler,
    CallbackQueryHandler,
    MessageHandler,
    ConversationHandler,
    ContextTypes,
    filters,
)

BOT_TOKEN = "YOUR_BOT_TOKEN"
ADMIN_ID = 123456789  # <-- Replace with your Telegram ID

logging.basicConfig(level=logging.INFO)

NAME, PACKAGE, PAYMENT = range(3)

# Start Command
async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    keyboard = [
        [InlineKeyboardButton("🌐 View Demo", url="https://gokuxedition.github.io/KAIxGEN.github.io")],
        [InlineKeyboardButton("💰 Pricing", callback_data="pricing")],
        [InlineKeyboardButton("🛒 Buy Now", callback_data="buy")],
        [InlineKeyboardButton("📩 Support", url="https://t.me/GOKUxEDITION")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text(
        "👑 *Welcome to KAIxGEN Portfolio Store*\n\n"
        "Premium AI Futuristic Portfolio 💎",
        reply_markup=reply_markup,
        parse_mode="Markdown"
    )

# Pricing
async def pricing(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()

    text = (
        "💎 *Portfolio Packages*\n\n"
        "🥉 Basic – ₹70\n"
        "• Lifetime Access\n"
        "• Mobile Optimized\n\n"
        "🥈 Pro – ₹299\n"
        "• Custom Branding\n"
        "• Priority Support\n\n"
        "🥇 Elite – ₹699\n"
        "• Full Customization\n"
        "• Logo Included\n"
        "• VIP Support\n"
    )

    await query.edit_message_text(text, parse_mode="Markdown")

# Buy Flow
async def buy(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    await query.edit_message_text("👤 Please enter your Full Name:")
    return NAME

async def get_name(update: Update, context: ContextTypes.DEFAULT_TYPE):
    context.user_data["name"] = update.message.text
    keyboard = [
        [InlineKeyboardButton("Basic – ₹70", callback_data="Basic")],
        [InlineKeyboardButton("Pro – ₹299", callback_data="Pro")],
        [InlineKeyboardButton("Elite – ₹699", callback_data="Elite")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await update.message.reply_text("📦 Select Package:", reply_markup=reply_markup)
    return PACKAGE

async def get_package(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["package"] = query.data

    keyboard = [
        [InlineKeyboardButton("UPI", callback_data="UPI")],
        [InlineKeyboardButton("Crypto", callback_data="Crypto")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    await query.edit_message_text("💳 Select Payment Method:", reply_markup=reply_markup)
    return PAYMENT

async def get_payment(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    context.user_data["payment"] = query.data

    user = query.from_user
    name = context.user_data["name"]
    package = context.user_data["package"]
    payment = context.user_data["payment"]

    summary = (
        f"📦 *Order Summary*\n\n"
        f"👤 Name: {name}\n"
        f"👤 Username: @{user.username}\n"
        f"📦 Package: {package}\n"
        f"💳 Payment: {payment}\n"
    )

    await query.edit_message_text(
        summary + "\n\n💬 Please complete payment and contact admin.",
        parse_mode="Markdown"
    )

    # Send to Admin
    await context.bot.send_message(
        ADMIN_ID,
        f"🆕 New Portfolio Order\n\n"
        f"Name: {name}\n"
        f"Username: @{user.username}\n"
        f"Package: {package}\n"
        f"Payment: {payment}"
    )

    return ConversationHandler.END

def main():
    app = Application.builder().token(BOT_TOKEN).build()

    conv_handler = ConversationHandler(
        entry_points=[CallbackQueryHandler(buy, pattern="buy")],
        states={
            NAME: [MessageHandler(filters.TEXT & ~filters.COMMAND, get_name)],
            PACKAGE: [CallbackQueryHandler(get_package)],
            PAYMENT: [CallbackQueryHandler(get_payment)],
        },
        fallbacks=[],
    )

    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(pricing, pattern="pricing"))
    app.add_handler(conv_handler)

    app.run_polling()

if __name__ == "__main__":
    main()
