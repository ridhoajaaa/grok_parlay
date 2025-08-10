from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import ContextTypes, JobQueue
from api_handler import OddsAPI
from utils import suggest_parlay
from config import ODDS_API_KEY
from datetime import datetime, timedelta
import pytz
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

# Simpan preferensi notifikasi (sementara di memori)
NOTIFICATIONS = {}  # {chat_id: {"match_id": {"home_team": str, "away_team": str, "commence_time": str}}}

def format_time(iso_time: str) -> str:
    """Format waktu ISO ke WITA (DD MMM YYYY, HH:MM WITA)."""
    try:
        utc_time = datetime.fromisoformat(iso_time.replace('Z', '+00:00'))
        wita_time = utc_time.astimezone(pytz.timezone('Asia/Makassar'))
        return wita_time.strftime("%d %b %H:%M WITA")
    except (ValueError, TypeError) as e:
        logger.error(f"Gagal memformat waktu: {iso_time}, error: {str(e)}")
        return "Waktu tidak tersedia"

async def send_notification(context: ContextTypes.DEFAULT_TYPE):
    """Mengirim notifikasi untuk pertandingan besar."""
    job = context.job
    chat_id, match_data = job.data
    response = (
        f"<b>🔔 Laga Besar!</b>\n"
        f"⚽ {match_data['home_team']} vs {match_data['away_team']}\n"
        f"🕒 {format_time(match_data['commence_time'])}\n"
        f"───\n"
        f"💡 Cek odds: /parlay"
    )
    try:
        await context.bot.send_message(chat_id=chat_id, text=response, parse_mode="HTML")
        logger.info(f"Notifikasi dikirim ke chat_id={chat_id} untuk pertandingan {match_data['home_team']} vs {match_data['away_team']}")
    except Exception as e:
        logger.error(f"Gagal mengirim notifikasi ke chat_id={chat_id}: {str(e)}")

async def start(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani perintah /start dengan sambutan menarik."""
    context.user_data.pop("league", None)  # Reset liga
    welcome_text = (
        f"<b>⚽ ParlayBot</b>\n"
        f"🔥 Menang besar sekarang!\n"
        f"───\n"
        f"⚽ <b>Laga</b>: Odds harian (/parlay EPL)\n"
        f"🎯 <b>Saran</b>: Taruhan jitu (/suggest)\n"
        f"📊 <b>Stats</b>: Performa tim (/stats Liverpool)\n"
        f"🔔 <b>Notif</b>: Laga besar (/notify)\n"
        f"───\n"
        f"🏆 Liga: EPL, La Liga, Serie A, Bundesliga, Ligue 1"
    )
    keyboard = [
        [InlineKeyboardButton("⚽ Laga", callback_data="parlay")]
    ]
    reply_markup = InlineKeyboardMarkup(keyboard)
    logger.info(f"Mengirim menu start ke user: {update.effective_user.id}, chat_id: {update.effective_chat.id}, from_callback: {bool(update.callback_query)}")
    try:
        if update.callback_query:
            await update.callback_query.message.edit_text(
                text=welcome_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
        else:
            await update.message.reply_text(
                welcome_text,
                reply_markup=reply_markup,
                parse_mode="HTML"
            )
    except Exception as e:
        logger.error(f"Gagal mengirim/edit pesan start: {str(e)}, chat_id={update.effective_chat.id}, message_id={getattr(update.message, 'message_id', 'Unknown')}")
        raise

async def parlay(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani perintah /parlay dengan daftar pertandingan berdasarkan liga."""
    api = OddsAPI(ODDS_API_KEY)
    today_str = datetime.now().strftime("%Y-%m-%d")
    league = context.args[0].lower() if context.args else None
    league_map = {
        "epl": "soccer_epl",
        "la liga": "soccer_spain_la_liga",
        "serie a": "soccer_italy_serie_a",
        "bundesliga": "soccer_germany_bundesliga",
        "ligue 1": "soccer_france_ligue_one"
    }
    league_key = league_map.get(league) if league else None
    context.user_data["league"] = league_key  # Simpan liga yang dipilih
    league_display = league.title() if league else "Semua Liga"
    logger.info(f"Memproses perintah /parlay untuk tanggal: {today_str}, liga: {league_display}, user: {update.effective_user.id}, chat_id: {update.effective_chat.id}, from_callback: {bool(update.callback_query)}")

    response = (
        f"<b>🏆 Parlay {league_display}</b>\n"
        f"🕒 {today_str}\n"
        f"───\n"
    )

    # Gabungkan laga langsung dan hari ini
    all_matches = []
    live_matches = await api.get_live_matches(league=league_key)
    today_matches = await api.get_matches(date_from=today_str, date_to=today_str, league=league_key)

    if "error" not in live_matches and live_matches:
        all_matches.extend(live_matches)
    if "error" not in today_matches and today_matches:
        live_match_ids = {match["id"] for match in live_matches} if "error" not in live_matches else set()
        all_matches.extend(match for match in today_matches if match["id"] not in live_match_ids)

    if not all_matches:
        response += f"⏳ Tidak ada laga di {league_display}.\n"
    else:
        logger.info(f"Menampilkan {len(all_matches)} pertandingan di /parlay untuk liga: {league_display}")
        for match in all_matches:
            odds_h2h = match.get("bookmakers", [{}])[0].get("markets", [{}])[0].get("outcomes", []) if match.get("bookmakers") else []
            odds_totals = match.get("bookmakers", [{}])[0].get("markets", [{}])[1].get("outcomes", []) if len(match.get("bookmakers", [{}])[0].get("markets", [])) > 1 else []
            h2h_text = "📊 Odds: Tidak tersedia" if len(odds_h2h) < 3 else (
                f"📊 {odds_h2h[0]['name']} Menang {odds_h2h[0]['price']} | Seri {odds_h2h[1]['price']} | {odds_h2h[2]['name']} Menang {odds_h2h[2]['price']}"
            )
            totals_text = "📈 O/U: Tidak tersedia" if len(odds_totals) < 2 else (
                f"📈 O {odds_totals[0]['point']} ({odds_totals[0]['price']}) | U {odds_totals[1]['point']} ({odds_totals[1]['price']})"
            )
            response += (
                f"⚽ {match['home_team']} vs {match['away_team']}\n"
                f"🕒 {format_time(match['commence_time'])}\n"
                f"{h2h_text}\n"
                f"{totals_text}\n"
                f"───\n"
            )

    response += "💡 Saran atau menu!"
    keyboard = [
        [InlineKeyboardButton("🎯 Saran", callback_data="suggest")],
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
        logger.error(f"Gagal mengirim/edit pesan parlay: {str(e)}, chat_id={update.effective_chat.id}, message_id={getattr(update.message, 'message_id', 'Unknown')}")
        raise

async def suggest(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani perintah /suggest dengan saran parlay berdasarkan liga yang dipilih."""
    api = OddsAPI(ODDS_API_KEY)
    today_str = datetime.now().strftime("%Y-%m-%d")
    league_key = context.user_data.get("league")  # Ambil liga dari user_data
    league_display = next((k.title() for k, v in {
        "epl": "soccer_epl",
        "la liga": "soccer_spain_la_liga",
        "serie a": "soccer_italy_serie_a",
        "bundesliga": "soccer_germany_bundesliga",
        "ligue 1": "soccer_france_ligue_one"
    }.items() if v == league_key), "Semua Liga")
    logger.info(f"Memproses perintah /suggest untuk tanggal: {today_str}, liga: {league_display}, user: {update.effective_user.id}, chat_id: {update.effective_chat.id}, from_callback: {bool(update.callback_query)}")

    response = (
        f"<b>🎯 Saran Parlay</b>\n"
        f"⚽ {league_display}\n"
        f"🕒 {today_str}\n"
        f"───\n"
    )

    today_matches = await api.get_matches(date_from=today_str, date_to=today_str, league=league_key)
    suggestions = await suggest_parlay(api, today_matches)
    if not suggestions:
        response += f"⏳ Tidak ada saran di {league_display}.\n"
    else:
        logger.info(f"Menampilkan {len(suggestions)} saran parlay di /suggest untuk liga: {league_display}")
        for suggestion in suggestions:
            response += (
                f"⚽ {suggestion['match']}\n"
                f"🎰 {suggestion['pick']}\n"
                f"💯 {suggestion['confidence']}% 🔥\n"
                f"───\n"
            )
    response += "💡 Laga atau menu!"
    keyboard = [
        [InlineKeyboardButton("⚽ Laga", callback_data="parlay")],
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
        logger.error(f"Gagal mengirim/edit pesan suggest: {str(e)}, chat_id={update.effective_chat.id}, message_id={getattr(update.message, 'message_id', 'Unknown')}")
        raise

async def notify(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani perintah /notify untuk mengatur notifikasi pertandingan besar."""
    api = OddsAPI(ODDS_API_KEY)
    today_str = datetime.now().strftime("%Y-%m-%d")
    chat_id = update.effective_chat.id
    logger.info(f"Memproses perintah /notify untuk user: {update.effective_user.id}, chat_id: {chat_id}, from_callback: {bool(update.callback_query)}")

    # Cari pertandingan besar (odds moneyline < 2.0 untuk tim favorit)
    today_matches = await api.get_matches(date_from=today_str, date_to=today_str)
    big_matches = []
    for match in today_matches:
        odds_h2h = match.get("bookmakers", [{}])[0].get("markets", [{}])[0].get("outcomes", []) if match.get("bookmakers") else []
        if len(odds_h2h) >= 3 and any(outcome["price"] < 2.0 for outcome in odds_h2h[:2]):  # Tim home atau away favorit
            big_matches.append({
                "match_id": match["id"],
                "home_team": match["home_team"],
                "away_team": match["away_team"],
                "commence_time": match["commence_time"]
            })

    if not big_matches:
        response = (
            f"<b>🔔 Notifikasi</b>\n"
            f"⏳ Tidak ada laga besar.\n"
            f"🕒 {today_str}\n"
            f"───\n"
            f"💡 Coba lagi besok!"
        )
        keyboard = [
            [InlineKeyboardButton("🏠 Menu", callback_data="start")]
        ]
    else:
        NOTIFICATIONS[chat_id] = {match["match_id"]: match for match in big_matches}
        response = (
            f"<b>🔔 Notifikasi Diatur!</b>\n"
            f"📅 Laga besar:\n"
            f"🕒 {today_str}\n"
            f"───\n"
        )
        for match in big_matches:
            response += (
                f"⚽ {match['home_team']} vs {match['away_team']}\n"
                f"🕒 {format_time(match['commence_time'])}\n"
                f"───\n"
            )
            # Jadwalkan notifikasi 1 jam sebelum pertandingan
            try:
                commence_time = datetime.fromisoformat(match["commence_time"].replace('Z', '+00:00'))
                notify_time = commence_time - timedelta(hours=1)
                wita_tz = pytz.timezone('Asia/Makassar')
                notify_time_wita = notify_time.astimezone(wita_tz)
                now_wita = datetime.now(wita_tz)
                if notify_time_wita > now_wita:
                    seconds_until_notify = (notify_time_wita - now_wita).total_seconds()
                    context.job_queue.run_once(
                        send_notification,
                        seconds_until_notify,
                        data=(chat_id, match),
                        name=f"notify_{chat_id}_{match['match_id']}"
                    )
                    logger.info(f"Notifikasi dijadwalkan untuk {match['home_team']} vs {match['away_team']} pada {notify_time_wita}")
            except Exception as e:
                logger.error(f"Gagal menjadwalkan notifikasi untuk {match['home_team']} vs {match['away_team']}: {str(e)}")
        response += "💡 Notif 1 jam sebelum laga!"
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
        logger.error(f"Gagal mengirim/edit pesan notify: {str(e)}, chat_id={update.effective_chat.id}, message_id={getattr(update.message, 'message_id', 'Unknown')}")
        raise

async def button(update: Update, context: ContextTypes.DEFAULT_TYPE):
    """Menangani klik tombol inline dengan mengganti pesan."""
    query = update.callback_query
    try:
        logger.info(f"Callback query diterima: data={query.data}, user={query.from_user.id}, chat_id={query.message.chat_id}, message_id={query.message.message_id}, chat_type={query.message.chat.type}, bot_id={context.bot.id}")
        await query.answer()
    except Exception as e:
        logger.error(f"Gagal memproses callback query: {str(e)}, query_data={query.data if query else 'None'}, user={query.from_user.id if query else 'Unknown'}, chat_id={query.message.chat_id if query else 'Unknown'}, message_id={query.message.message_id if query else 'Unknown'}")
        return

    if query.data == "suggest":
        await suggest(update, context)
    elif query.data == "start":
        await start(update, context)
    elif query.data == "parlay":
        await parlay(update, context)