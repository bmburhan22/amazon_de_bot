# Amazon.de Bot

Simple Amazon.de automation bot using Playwright.

## Setup

1. **Install Python 3.8+**
2. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```
3. **Install Playwright browsers:**
   ```bash
   playwright install
   ```

## Configuration

1. **Create `amazon_accounts.txt`:**
   ```
   email1@example.com emailpassword1 amazonpassword1
   email2@example.com emailpassword2 amazonpassword2
   ```

2. **Create `proxies.txt`:**
   ```
   username1:password1@host1:port1
   username2:password2@host2:port2
   ```

## Run

```bash
python amazon_bot.py
```

## What it does

- Logs into Amazon.de accounts
- Browses 5 random products
- Adds 2 products to wishlist
- Cancels Prime if active
- Logs everything to `amazon_bot_logs.json`
- Takes screenshots on errors
- Retries failed operations once

## Files

- `amazon_bot.py` - Main bot script
- `amazon_accounts.txt` - Your Amazon credentials
- `proxies.txt` - Your proxy servers
- `amazon_bot_logs.json` - Generated logs
- `screenshots/` - Error screenshots
