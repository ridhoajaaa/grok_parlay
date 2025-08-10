from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes
from api_handler import FootballAPI
from config import API_FOOTBALL_KEY
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def stats(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani perintah /stats untuk menampilkan statistik tim."""
    if not context.args:
        response = (
            f"<b>📊 Stats Tim</b>\n"
            f"Masukkan nama tim:\n"
            f"Contoh: /stats Liverpool\n"
            f"───\n"
            f"💡 Kembali ke menu!"
        )
        keyboard = [
            [InlineKeyboardButton("🏠 Menu", callback_data="start")]
        ]
    else:
        team = " ".join(context.args).title()
        logger.info(f"Memproses perintah /stats untuk tim: {team}, user: {update.effective_user.id}, chat_id: {update.effective_chat.id}, from_callback: {bool(update.callback_query)}")
        api = FootballAPI(API_FOOTBALL_KEY)
        team_stats = await api.get_team_stats(team)
        if not team_stats:
            response = (
                f"<b>📊 Stats Tim: {team}</b>\n"
                f"⏳ Tidak ada data.\n"
                f"Coba ejaan lain!\n"
                f"───\n"
                f"💡 Kembali ke menu!"
            )
            keyboard = [
                [InlineKeyboardButton("🏠 Menu", callback_data="start")]
            ]
        else:
            response = (
                f"<b>📊 Stats Tim: {team}</b>\n"
                f"📅 5 Laga: {team_stats['last_5']}\n"
                f"⚽ Gol Avg: {team_stats['avg_goals']}\n"
                f"🏆 Menang: {team_stats['wins']}\n"
                f"🤝 Seri: {team_stats['draws']}\n"
                f"💔 Kalah: {team_stats['losses']}\n"
                f"───\n"
                f"💡 Kembali ke menu!"
            )
            keyboard = [
                [InlineKeyboardButton("🏠 Menu", callback_data="start")]
            ]
    reply_markup = InlineKeyboardMarkup(keyboard)

    try:
        if update.callback_query:
            await update.callback_query.message.edit_text(
                text=response,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text(
                response,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
    except Exception as e:
        logger.error(f"Gagal mengirim/edit pesan stats: {str(e)}, chat_id={update.effective_chat.id}, message_id={getattr(update.message, 'message_id', 'Unknown')}")
        raise