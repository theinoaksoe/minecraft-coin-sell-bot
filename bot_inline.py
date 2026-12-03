import os
import logging
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup, CopyTextButton
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, MessageHandler, filters, ContextTypes

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

WELCOME_TEXT = "Minecraft coin sell bot"

# Exact replies as given by karno on 2026-12-03 20:21.
REPLIES = {
    "buy": "1️⃣ Bot မှာ ဝယ်ချင်တဲ့ plan နဲ့ ပြောစာကိုတွဲပို့ပေးထားပါ\n2️⃣ မဝယ်ခင် ဈေးနှုန်းကို သေချာ စစ်ဆေးပြီးမှ ဝယ်ပေးပါ\n3️⃣ Plan နဲ့ လွဲတဲ့ငွေ ပိုနေတာမျိုး၊ လိုနေတာမျိုး လုံးဝမဖြစ်အောင် သေချာ စစ်ဆေးပြီးမှ လွှဲပါ",
    "price": "Plan 1 - 10000 kyats\n\nPlan 2 - 30000 kyats\n\nPlan 3 - 50000 kyats\n\nတစ်ရက်တစ်ခြား ဈေးအပြောင်းအလဲတေ ရှိနိုင်တာဖြစ်လို့ ဈေးနှုန်းကို အသေမှတ်မထားပါနဲ့\nဒါပေမဲ့ bot က‌ပေးထားတဲ့ ဈေးနှုန်းတေကတော့ အမှန်ပါ\nဒါကြောင့် မဝယ်မှီခင် ဈေးနှုန်းကို ပြန်ပြန်ကြည့်ပေးပါ",
    "pay": "ငွေလွှဲတဲ့ အခါ (Minecraft) လို့ပြေစာမှာရေးပေးပါ၊ ပြေစာမှားနေပါက ငွေအဆုံးပါ\n\nလွှဲရမယ့်နံပါတ်\n\nKpay - 09111222332\n\nWave pay မရှိသေးပါ\nနောက်ပိုင်း Wave pay ထည့်ပေးပါမယ်",
}

FALLBACK_TEXT = "အကူအညီအတွက်\n\nadmin acc - @sigma67"

KPAY_NUMBER = "09111222332"

def main_menu():
    keyboard = [
        [InlineKeyboardButton("🛒 ဝယ်နည်း ?", callback_data="buy")],
        [InlineKeyboardButton("💸 ဈေးနှုန်း ?", callback_data="price")],
        [InlineKeyboardButton("📱 ငွေလွှဲနည်း ?", callback_data="pay")],
    ]
    return InlineKeyboardMarkup(keyboard)

def copy_kpay_keyboard():
    return InlineKeyboardMarkup([
        [InlineKeyboardButton(f"📋 {KPAY_NUMBER} ကို Copy လုပ်ရန်",
                              copy_text=CopyTextButton(text=KPAY_NUMBER))],
    ])

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(WELCOME_TEXT, reply_markup=main_menu())

async def on_button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    query = update.callback_query
    await query.answer()
    key = query.data
    text = REPLIES.get(key)
    if not text:
        return
    if key == "pay":
        # Kpay number button copies the number in one tap.
        await query.message.reply_text(text, reply_markup=copy_kpay_keyboard())
    else:
        await query.message.reply_text(text)

async def on_text(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Photos, and photo+text together: say nothing.
    if update.message.photo or update.message.caption:
        return
    # Any other unspecified text: fallback reply only.
    await update.message.reply_text(FALLBACK_TEXT)

async def on_photo(update: Update, context: ContextTypes.DEFAULT_TYPE):
    # Photos: say nothing, even with a caption.
    return

def main():
    token = os.environ.get("TELEGRAM_BOT_TOKEN")
    if not token:
        raise SystemExit("TELEGRAM_BOT_TOKEN မရှိသေးဘူး။")
    app = Application.builder().token(token).build()
    app.add_handler(CommandHandler("start", start))
    app.add_handler(CallbackQueryHandler(on_button))
    app.add_handler(MessageHandler(filters.PHOTO, on_photo))
    app.add_handler(MessageHandler(filters.TEXT & ~filters.COMMAND, on_text))

    webhook_url = os.environ.get("WEBHOOK_URL", "").rstrip("/")
    port = int(os.environ.get("PORT", "10000"))
    if webhook_url:
        logger.info("Starting with webhook: %s", webhook_url)
        app.run_webhook(
            listen="0.0.0.0",
            port=port,
            url_path=token,
            webhook_url=f"{webhook_url}/{token}",
        )
    else:
        logger.info("Starting with polling...")
        app.run_polling()

if __name__ == "__main__":
    main()
