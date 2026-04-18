import asyncio
import json
import random
from playwright.async_api import async_playwright
from shopritebot.scraper.shoprite import (
    spoof_browser_fingerprint,
    simulate_human_interactions,
    debug_page,
    dismiss_popup,
    extract_product_info
)
from shopritebot.data.database import init_database, save_to_database
from shopritebot.analysis.price_analysis import find_cheapest_items, analyze_price, normalize_unit_price
from shopritebot.notifications.email_alert import check_and_alert

async def run_scraper(
    url: str = "https://www.shoprite.com/sm/pickup/rsid/573",
    keyword: str = "chicken wing",
    store_id: str = "573",
    target_price: float | None = None,
    email_config: dict | None = None,
    retries: int = 2
):
    init_database()

    for attempt in range(retries):
        async with async_playwright() as p:
            browser = await p.chromium.launch(headless=False)
            context = await browser.new_context(
                viewport={'width': 1920, 'height': 1080},
                user_agent='Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
                locale='en-US',
                timezone_id='America/New_York'
            )
            await spoof_browser_fingerprint(context)
            page = await context.new_page()

            print(f"Attempt {attempt + 1}: Navigating to {url}")
            try:
                await page.goto(url, wait_until='domcontentloaded', timeout=30000)
                await asyncio.sleep(random.uniform(1, 3))
                await debug_page(page)

                if "/sm/pickup/rsid/573" not in page.url:
                    print(f"Unexpected URL: {page.url}, retrying...")
                    await browser.close()
                    continue

                await simulate_human_interactions(page)

                search_selectors = [
                    'input#searchInputField-desktop',
                    'input[data-testid="desktop-searchInputBox-testId"]',
                    'input[name="q"]:not(#vendor-search-handler)'
                ]
                search_input = None
                for selector in search_selectors:
                    search_input = page.locator(selector)
                    if await search_input.count() > 0:
                        break

                if not search_input or await search_input.count() == 0:
                    raise Exception("Search input not found")

                await search_input.wait_for(timeout=10000)
                await search_input.click(force=True)
                await simulate_human_interactions(page)
                await dismiss_popup(page) 
                await search_input.type(keyword, delay=random.uniform(50, 150))
                await page.keyboard.press("Enter")
                await asyncio.sleep(random.uniform(2, 4))
                await page.wait_for_load_state('domcontentloaded', timeout=10000)

                items = await extract_product_info(page, keyword)

                if not items:
                    print("No items found")
                    await page.screenshot(path=f"error_screenshot_attempt_{attempt + 1}.png")
                    await browser.close()
                    continue

                save_to_database(items, store_id)
                if target_price and email_config:
                    check_and_alert(items, target_price, email_config)
                cheapest = find_cheapest_items(items, 3)

                print(f"\nFound {len(items)} items:")
                for i, item in enumerate(items, 1):
                    print(f"{i}. {item['name']} — {item['price_text']}")

                print("\nThree Cheapest:")
                for i, item in enumerate(cheapest, 1):
                    print(f"{i}. {item['name']}")
                    print(f"   Price: {item['price_text']}")
                    print(f"   Analysis: {analyze_price(item['name'], item['price'])}")

                output = {"store_id": store_id, "keyword": keyword, "items": items, "cheapest_three": cheapest}
                with open("chicken_wings_data.json", "w") as f:
                    json.dump(output, f, indent=2)

                await page.screenshot(path="search_results_screenshot.png")
                await browser.close()
                return

            except Exception as e:
                print(f"Attempt {attempt + 1} failed: {e}")
                await page.screenshot(path=f"error_screenshot_attempt_{attempt + 1}.png")
                await browser.close()

    print("All retries failed.")

if __name__ == "__main__":
    with open("shopping_list.json") as f:
        config = json.load(f)
    
    store_id = config["store_id"]
    store_url = config["store_url"]
    
    for item in config["items"]:
        keyword = item["keyword"]
        target_price = item.get("target_price")
        print(f"\n--- Searching for: {keyword} (target: ${target_price}) ---")
        asyncio.run(run_scraper(url=store_url, keyword=keyword, store_id=store_id))