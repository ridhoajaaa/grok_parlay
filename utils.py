import logging

# Setup logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(name)s - %(levelname)s - %(message)s')
logger = logging.getLogger(__name__)

async def suggest_parlay(api, matches):
    """Menghasilkan saran parlay berdasarkan odds tertinggi."""
    suggestions = []
    if not matches or "error" in matches:
        return suggestions

    for match in matches:
        odds_h2h = match.get("bookmakers", [{}])[0].get("markets", [{}])[0].get("outcomes", []) if match.get("bookmakers") else []
        odds_totals = match.get("bookmakers", [{}])[0].get("markets", [{}])[1].get("outcomes", []) if len(match.get("bookmakers", [{}])[0].get("markets", [])) > 1 else []
        
        # Inisialisasi variabel untuk saran
        best_pick = None
        best_confidence = 0
        
        # Cek moneyline (h2h)
        if len(odds_h2h) >= 3:
            outcomes = [
                {"name": f"{odds_h2h[0]['name']} Menang", "price": odds_h2h[0]["price"]},
                {"name": "Seri", "price": odds_h2h[1]["price"]},
                {"name": f"{odds_h2h[2]['name']} Menang", "price": odds_h2h[2]["price"]}
            ]
            best_outcome = min(outcomes, key=lambda x: x["price"])
            implied_prob = 1 / best_outcome["price"] * 100
            if implied_prob > best_confidence:
                best_pick = best_outcome["name"]
                best_confidence = implied_prob
        
        # Cek over/under
        if len(odds_totals) >= 2:
            outcomes = [
                {"name": f"Over {odds_totals[0]['point']} Gol", "price": odds_totals[0]["price"]},
                {"name": f"Under {odds_totals[1]['point']} Gol", "price": odds_totals[1]["price"]}
            ]
            best_outcome = min(outcomes, key=lambda x: x["price"])
            implied_prob = 1 / best_outcome["price"] * 100
            if implied_prob > best_confidence:
                best_pick = best_outcome["name"]
                best_confidence = implied_prob
        
        # Tambahkan saran jika ada
        if best_pick:
            suggestions.append({
                "match": f"{match['home_team']} vs {match['away_team']}",
                "pick": best_pick,
                "confidence": round(best_confidence, 2)
            })

    logger.info(f"Generated {len(suggestions)} parlay suggestions")
    return suggestions