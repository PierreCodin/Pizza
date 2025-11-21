import os
import time
import random
import requests
from bs4 import BeautifulSoup

AMAZON_URL = "https://www.amazon.it/-/en/gp/product/B0DTKCCFMK/ref=ox_sc_saved_image_1"
TARGET_PRICE = float(os.getenv("TARGET_PRICE", 39.8))

# Intervalle entre vérifications – tu peux descendre jusqu’à 10 sec max.
CHECK_INTERVAL = float(os.getenv("CHECK_INTERVAL", 12))

DISCORD_WEBHOOK = os.getenv("DISCORD_WEBHOOK")

USER_AGENTS = [
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64)",
    "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7)"
]

HEADERS = {
    "Accept-Language": "en-US,en;q=0.9,it;q=0.8"
}

def get_price():
    try:
        headers = HEADERS.copy()
        headers["User-Agent"] = random.choice(USER_AGENTS)

        r = requests.get(AMAZON_URL, headers=headers, timeout=6)
        
        # Si Amazon bloque → captcha → retour None
        if "automated access" in r.text.lower() or "captcha" in r.text.lower():
            print("⚠️ Amazon a renvoyé un CAPTCHA. Pause 20 sec...")
            time.sleep(20)
            return None

        soup = BeautifulSoup(r.text, "lxml")
        price_el = soup.select_one("#corePrice_feature_div .a-offscreen")

        if not price_el:
            print("⚠️ Prix introuvable (Amazon throttle).")
            return None

        price_text = price_el.get_text().strip().replace("€", "").replace(",", ".")
        return float(price_text)

    except Exception as e:
        print("❌ Erreur scraping :", e)
        return None


def send_discord_message(price):
    if not DISCORD_WEBHOOK:
        print("❌ Webhook Discord manquant.")
        return

    payload = {
        "content": f"🔥 **PRIX SNIPÉ : {price}€ !**\n{AMAZON_URL}"
    }

    try:
        requests.post(DISCORD_WEBHOOK, json=payload)
        print("📨 Alerte Discord envoyée !")
    except Exception as e:
        print("❌ Erreur envoi Discord :", e)


if __name__ == "__main__":
    print("🚀 Ultra-Fast Amazon Price Sniper démarré !")
    print(f"🎯 Prix cible : {TARGET_PRICE}€")
    print(f"⏱️ Check toutes les {CHECK_INTERVAL} secondes")

    last_good_price = None

    while True:
        price = get_price()
        print(f"🔎 Prix détecté : {price}")

        if price and price != last_good_price:  # évite spam
            last_good_price = price

        if price is not None and price <= TARGET_PRICE:
            send_discord_message(price)
            time.sleep(3)  # Mini pause anti-spam

        time.sleep(CHECK_INTERVAL)
