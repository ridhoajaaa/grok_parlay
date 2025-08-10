ParlayBot
A Telegram bot for football fans, providing live and upcoming match details, odds, and parlay betting suggestions using the API-Football service.
Features

Live Matches: View ongoing matches with real-time scores and odds.
Upcoming Matches: See matches scheduled within the next 3 days with odds.
Parlay Suggestions: Get up to 3 team suggestions for parlay bets based on recent form.
User-Friendly Interface: Uses Markdown formatting and inline buttons for navigation.

Setup

Get API Key:

Sign up at API-Football for a free API key.


Create Telegram Bot:

Message @BotFather on Telegram to create a bot and obtain your TELEGRAM_TOKEN.


Install Dependencies:
pip install -r requirements.txt


Configure Environment Variables (recommended):
export API_FOOTBALL_KEY="your_api_football_key"
export TELEGRAM_TOKEN="your_telegram_bot_token"

Alternatively, update config.py with your keys.

Run the Bot:
python main.py



Usage

Start the bot with /start in Telegram.
Choose options via inline buttons: Live Matches, Upcoming Matches, or Parlay Suggestions.

Project Structure
parlay_bot/
├── main.py
├── api_handler.py
├── bot_handler.py
├── utils.py
├── config.py
├── requirements.txt
├── README.md
└── .env

Notes

The free API-Football plan has request limits; check the dashboard for details.
Enhance the bot by adding more stats or commands in utils.py or bot_handler.py.
