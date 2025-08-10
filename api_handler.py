import aiohttp
import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

class OddsAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://api.the-odds-api.com/v4/sports"

    async def get_matches(self, date_from: str, date_to: str, league: str = None):
        """Mengambil daftar pertandingan untuk tanggal tertentu."""
        sport = league or "soccer"
        url = f"{self.base_url}/{sport}/odds/?apiKey={self.api_key}&regions=us&markets=h2h,totals&oddsFormat=decimal&dateFormat=iso&dateFrom={date_from}&dateTo={date_to}"
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url) as response:
                    if response.status != 200:
                        logger.error(f"Gagal mengambil data pertandingan: status={response.status}, url={url}")
                        return {"error": f"HTTP {response.status}"}
                    data = await response.json()
                    logger.info(f"Berhasil mengambil {len(data)} pertandingan untuk liga: {league or 'semua'}")
                    return data
            except Exception as e:
                logger.error(f"Error mengambil pertandingan: {str(e)}, url={url}")
                return {"error": str(e)}

    async def get_live_matches(self, league: str = None):
        """Mengambil daftar pertandingan langsung."""
        sport = league or "soccer"
        url = f"{self.base_url}/{sport}/odds/?apiKey={self.api_key}&regions=us&markets=h2h,totals&oddsFormat=decimal&dateFormat=iso"
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url) as response:
                    if response.status != 200:
                        logger.error(f"Gagal mengambil data pertandingan langsung: status={response.status}, url={url}")
                        return {"error": f"HTTP {response.status}"}
                    data = await response.json()
                    logger.info(f"Berhasil mengambil {len(data)} pertandingan langsung untuk liga: {league or 'semua'}")
                    return data
            except Exception as e:
                logger.error(f"Error mengambil pertandingan langsung: {str(e)}, url={url}")
                return {"error": str(e)}

class FootballAPI:
    def __init__(self, api_key: str):
        self.api_key = api_key
        self.base_url = "https://v3.football.api-sports.io"

    async def get_team_stats(self, team_name: str):
        """Mengambil statistik tim dari api-football."""
        # Pertama, cari ID tim berdasarkan nama
        url = f"{self.base_url}/teams?search={team_name}"
        headers = {"x-apisports-key": self.api_key}
        async with aiohttp.ClientSession() as session:
            try:
                async with session.get(url, headers=headers) as response:
                    if response.status != 200:
                        logger.error(f"Gagal mencari tim {team_name}: status={response.status}, url={url}")
                        return None
                    data = await response.json()
                    teams = data.get("response", [])
                    if not teams:
                        logger.warning(f"Tidak ada tim ditemukan untuk: {team_name}")
                        return None
                    team_id = teams[0]["team"]["id"]  # Ambil tim pertama yang cocok
                    logger.info(f"Ditemukan tim {team_name} dengan ID {team_id}")
            except Exception as e:
                logger.error(f"Error mencari tim {team_name}: {str(e)}, url={url}")
                return None

        # Ambil statistik tim (musim 2025, liga apa pun)
        url = f"{self.base_url}/teams/statistics?season=2025&team={team_id}"
        try:
            async with session.get(url, headers=headers) as response:
                if response.status != 200:
                    logger.error(f"Gagal mengambil statistik tim {team_name}: status={response.status}, url={url}")
                    return None
                data = await response.json()
                stats = data.get("response", {})
                if not stats:
                    logger.warning(f"Tidak ada statistik untuk tim {team_name}")
                    return None
                form = stats.get("form", "N/A")[:5]  # Ambil 5 pertandingan terakhir
                goals_avg = stats.get("goals", {}).get("for", {}).get("total", {}).get("average", {}).get("total", "0")
                fixtures = stats.get("fixtures", {})
                wins = fixtures.get("wins", {}).get("total", 0)
                draws = fixtures.get("draws", {}).get("total", 0)
                losses = fixtures.get("losses", {}).get("total", 0)
                logger.info(f"Berhasil mengambil statistik untuk tim {team_name}")
                return {
                    "last_5": form,
                    "avg_goals": float(goals_avg) if goals_avg else 0.0,
                    "wins": wins,
                    "draws": draws,
                    "losses": losses
                }
        except Exception as e:
            logger.error(f"Error mengambil statistik tim {team_name}: {str(e)}, url={url}")
            return None