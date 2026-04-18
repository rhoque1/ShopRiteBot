import schedule
import time
import asyncio
import json
from shopritebot.scraper.main import run_scraper
from shopritebot.dashboard.price_chart import plot_price_trends

def run_daily_job():
    print("Running scheduled scrape...")
    with open("shopping_list.json") as f:
        config = json.load(f)

    store_id = config["store_id"]
    store_url = config["store_url"]

    for item in config["items"]:
        keyword = item["keyword"]
        target_price = item.get("target_price")
        print(f"\n--- Searching for: {keyword} (target: ${target_price}) ---")
        asyncio.run(run_scraper(url=store_url, keyword=keyword, store_id=store_id, target_price=target_price, email_config=config.get("email")))

    plot_price_trends()
    print("Daily job complete.")

if __name__ == "__main__":
    print("Scheduler started. Bot will run daily at 09:00 AM.")
    run_daily_job()  # run once immediately on start

    schedule.every().day.at("09:00").do(run_daily_job)

    while True:
        schedule.run_pending()
        time.sleep(60)