from telegram.ext import ApplicationBuilder, CommandHandler, CallbackQueryHandler
from bot_handler import start, parlay, suggest, notify, button
from stats_handler import stats
from config import TELEGRAM_TOKEN
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

if __name__ == "__main__":
    if not TELEGRAM_TOKEN:
        logger.error("TELEGRAM_TOKEN tidak ditemukan di config.py atau .env")
        raise ValueError("TELEGRAM_TOKEN tidak boleh kosong. Periksa .env atau config.py.")
    logger.info(f"Starting bot with token: {TELEGRAM_TOKEN[:10]}...")
    try:
        app = ApplicationBuilder().token(TELEGRAM_TOKEN).build()
        app.add_handler(CommandHandler("start", start))
        app.add_handler(CommandHandler("parlay", parlay))
        app.add_handler(CommandHandler("suggest", suggest))
        app.add_handler(CommandHandler("stats", stats))
        app.add_handler(CommandHandler("notify", notify))
        app.add_handler(CallbackQueryHandler(button, pattern=None))
        logger.info("Bot running with handlers: start, parlay, suggest, stats, notify, button")
        app.run_polling(drop_pending_updates=True, allowed_updates=["message", "callback_query"])
    except Exception as e:
        logger.error(f"Gagal memulai bot: {str(e)}")
        raise