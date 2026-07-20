# Telegram Anxiety & Depression Screening Bot

A Telegram bot that administers short, multilingual anxiety and depression screening questionnaires, paired with a set of scripts that collect Telegram channel data (posts and comments) from Ukrainian IT communities for related analysis.

## What it does

- **`telegram_bot.py`** — The main bot. Users start a conversation with `/start`, choose a language (**EN / RU / UA**), then take a short anxiety or depression screening quiz (GAD-7 / PHQ-9 style questions, answered on a 4-point scale: never → almost every day).
- Results are scored and saved to `results.txt`.
- An **admin command** (`/admin`, password-protected) lets an authorized user retrieve the accumulated results file.
- **`main.py`** — Uses [Telethon](https://docs.telethon.dev/) to scrape posts and comments from a Telegram channel (e.g. `fivekusd`) and export them to CSV for further analysis.
- The `.csv` files (`djinni.csv`, `dou.csv`, `devukraine.csv`, `fivekusd.csv`, and their `_comments` counterparts) are collected message datasets from Ukrainian IT-related Telegram channels, used as source data for this research.

## Project Structure

| File | Description |
|---|---|
| `telegram_bot.py` | Main bot logic: language selection, quiz flow, scoring, admin access |
| `main.py` | Telethon script that scrapes channel messages & comments into CSV |
| `data.csv` | Collected messages dataset |
| `djinni.csv` / `djinni_comments.csv` | Messages and comments scraped from the Djinni Telegram channel |
| `dou.csv` | Messages scraped from the DOU Telegram channel |
| `devukraine.csv` | Messages scraped from the DevUkraine Telegram channel |
| `fivekusd.csv` / `fivekusd_comments.csv` | Messages and comments scraped from the fivekusd Telegram channel |

## Requirements

```bash
pip install python-telegram-bot telethon pandas
```

## Setup

1. Create a Telegram bot via [@BotFather](https://t.me/BotFather) and get your bot token.
2. Get your own `api_id` and `api_hash` from [my.telegram.org](https://my.telegram.org) (needed for `main.py`, the data-collection script).
3. Replace the placeholder token/credentials in `telegram_bot.py` and `main.py` with your own — **never commit real tokens or API keys to a public repository.**
4. Set your own admin password in `telegram_bot.py` (`admin_password`).

## Running the bot

```bash
python telegram_bot.py
```

Then message your bot on Telegram and send `/start` to begin.

## Running the data collector

```bash
python main.py
```

This connects to Telegram via Telethon, pulls recent messages (and their comments/replies) from the target channel, and saves them as CSV files.
