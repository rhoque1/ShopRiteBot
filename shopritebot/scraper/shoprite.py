import asyncio
import random
from playwright.async_api import async_playwright, BrowserContext, Page
from shopritebot.analysis.price_analysis import parse_price, clean_price_text, normalize_unit_price

def is_valid_product_name(text: str) -> bool:
    if not text or len(text.strip()) < 5 or len(text.strip()) > 100:
        return False
    if '$' in text or any(word in text.lower() for word in ['add', 'remove', 'quantity', 'qty', 'price', 'sale']):
        return False
    return True

async def simulate_human_interactions(page: Page):
    viewport = await page.evaluate("() => ({ width: window.innerWidth, height: window.innerHeight })")
    width, height = viewport['width'], viewport['height']
    for _ in range(5):
        x = random.randint(100, width - 100)
        y = random.randint(100, height - 100)
        await page.mouse.move(x, y, steps=10)
        await asyncio.sleep(random.uniform(0.1, 0.5))
    await page.evaluate("window.scrollBy(0, window.innerHeight / 2)")
    await asyncio.sleep(random.uniform(0.5, 1))

async def spoof_browser_fingerprint(context: BrowserContext):
    await context.add_init_script("""
        Object.defineProperty(navigator, 'webdriver', { get: () => false });
        Object.defineProperty(navigator, 'language', { get: () => 'en-US' });
        Object.defineProperty(navigator, 'hardwareConcurrency', { get: () => 8 });
        Object.defineProperty(navigator, 'deviceMemory', { get: () => 8 });
        Object.defineProperty(navigator, 'platform', { get: () => 'Win32' });
        Object.defineProperty(window, 'screen', {
            get: () => ({ width: 1920, height: 1080, colorDepth: 24 })
        });
        Object.defineProperty(window, 'devicePixelRatio', { get: () => 1 });
        Intl.DateTimeFormat = () => ({
            resolvedOptions: () => ({ timeZone: 'America/New_York' })
        });
        Date.prototype.getTimezoneOffset = () => -240;
        navigator.userAgentData = {
            brands: [{ brand: 'Chromium', version: '120' }, { brand: 'Google Chrome', version: '120' }],
            mobile: false,
            platform: 'Windows',
            getHighEntropyValues: async () => ({
                platform: 'Windows',
                platformVersion: '10.0',
                model: '',
                uaFullVersion: '120.0.6099.71'
            })
        };
    """)

async def debug_page(page: Page):
    title = await page.title()
    url = page.url
    html = await page.content()
    print(f"Page title: {title}")
    print(f"Current URL: {url}")
    print(f"Page HTML snippet: {html[:500]}...")

async def dismiss_popup(page: Page):
    """Dismiss any modal/popup that appears on page load."""
    try:
        await page.wait_for_selector('#popupContainer', timeout=5000)
        await page.evaluate("document.getElementById('popupContainer').remove()")
        print("Popup dismissed")
        await asyncio.sleep(random.uniform(0.5, 1))
    except:
        print("No popup found, continuing...")

async def extract_product_info(page: Page, keyword: str = "chicken wing") -> list:
    await page.evaluate("window.scrollTo(0, document.body.scrollHeight)")
    await asyncio.sleep(random.uniform(1, 2))

    items = []
    page_num = 1

    while True:
        print(f"Processing page {page_num}")
        await page.wait_for_selector('[class*="ProductCard"], [class*="product-card"], [data-testid*="product"]', timeout=15000)

        cards = page.locator('[class*="ProductCard"], [class*="product-card"]')
        count = await cards.count()
        print(f"Found {count} product cards on page {page_num}")

        for i in range(count):
            try:
                card = cards.nth(i)
                card_text = await card.inner_text()
                lines = [l.strip() for l in card_text.splitlines() if l.strip()]
                name = next((l for l in lines if len(l) > 5 and '$' not in l and not l.lower().startswith(('add','qty','remove'))), "Unknown")
                price_text = next((l for l in lines if '$' in l), None)
                price_numeric = parse_price(price_text) if price_text else None
                dollar_lines = [l for l in lines if '$' in l]
                unit_price_text = dollar_lines[1] if len(dollar_lines) > 1 else None
                unit_price_numeric = normalize_unit_price(clean_price_text(unit_price_text)) if unit_price_text else None

                if keyword.lower() in name.lower() and price_numeric:
                    if any(i["price"] == price_numeric and (i["name"] == name or name in i["name"] or i["name"] in name) for i in items):
                        continue
                    items.append({
                        "name": name,
                        "price": price_numeric,
                        "price_text": clean_price_text(price_text),
                        "unit_price": unit_price_numeric,
                        "unit_price_text": clean_price_text(unit_price_text),
                        "unit_price_per_oz": unit_price_numeric
                    })
                    print(f"  Found: {name} — {price_text}")

            except Exception as e:
                print(f"Error on card {i}: {e}")
                continue

        next_button = page.locator('button:has-text("Next"), [aria-label*="next page"]')
        if await next_button.count() > 0 and await next_button.first.is_enabled():
            await next_button.first.click()
            await asyncio.sleep(random.uniform(2, 4))
            await page.wait_for_load_state('domcontentloaded', timeout=10000)
            page_num += 1
        else:
            break

    return items