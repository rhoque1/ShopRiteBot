# ShopRiteBot 🛒

An automated grocery price tracking system that scrapes real-time prices from ShopRite, stores historical data, and alerts you when prices drop below your target.

## Features

- **Automated web scraping** using Playwright to extract live grocery prices from ShopRite
- **SQLite database** for historical price tracking with duplicate prevention
- **Pandas-powered analytics** computing average, min, and max prices per product
- **Matplotlib price trend charts** visualizing price history over time
- **Shopping list driven** — track any grocery item, not just chicken wings
- **Email alerts** via Gmail when a product drops below your target price
- **Daily scheduler** for fully automated 24/7 operation
- **Windows Task Scheduler integration** for running without keeping a terminal open

## Project Structure
shopritebot/
├── scraper/         # Playwright scraping logic and main entry point
├── data/            # SQLite database layer
├── analysis/        # Pandas analytics and price analysis
├── notifications/   # Email alert system
└── dashboard/       # Matplotlib chart generation

## Setup

1. Install dependencies:
pip install playwright pandas matplotlib schedule
playwright install chromium

2. Configure your shopping list in `shopping_list.json`

3. Run the bot:
python -m shopritebot.scraper.main

4. Run the scheduler for daily automation:
python -m shopritebot.scheduler

## Tech Stack

- Python 3.12
- Playwright
- SQLite
- Pandas
- Matplotlib
- smtplib