from playwright.sync_api import sync_playwright
import random
import json, os
from datetime import datetime
from urllib.parse import urljoin

base_url = "https://www.amazon.de"
sign_in_url = "https://www.amazon.de/-/en/ap/signin?openid.pape.max_auth_age=0&openid.return_to=https%3A%2F%2Fwww.amazon.de%2F%3Fref_%3Dnav_ya_signin&openid.identity=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0%2Fidentifier_select&openid.assoc_handle=deflex&openid.mode=checkid_setup&openid.claimed_id=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0%2Fidentifier_select&openid.ns=http%3A%2F%2Fspecs.openid.net%2Fauth%2F2.0"
page_url = "https://www.amazon.de/s?k=amazon+basics"
prime_cancel_url = "https://www.amazon.de/-/en/mm/pipeline/cancellation?cp=cafebaseline&pId=CANCELLATION&ref=pcen_int_cn_cafe_cont_btn"

proxies_filename = "proxies.txt"
accounts_filename = "amazon_accounts.txt"
logs_filename = "amazon_bot_logs.json"
screenshots_dir = "screenshots"
min_delay = 1
max_delay = 2
products_to_add = 2
products_to_browse = 5

wishlist_name = "Wishlist"

# Global logs list
logs = []

# Create screenshots directory
if not os.path.exists(screenshots_dir):
    os.makedirs(screenshots_dir)

def log_step(step, status, details="", error="", screenshot=""):
    """Log a step with structured data"""
    log_entry = {
        "step": step,
        "status": status,
        "timestamp": datetime.now().isoformat(),
        "details": details,
        "error": error,
        "screenshot": screenshot
    }
    logs.append(log_entry)
    print(f"{step}: {status} - {details}")
    if error:
        print(f"Error: {error}")
    if screenshot:
        print(f"Screenshot: {screenshot}")
    
    with open(logs_filename, "w", encoding="utf-8") as f:
        json.dump(logs, f, indent=2)

def take_screenshot(page, name):
    """Take screenshot on error"""
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    filename = f"{name}_{timestamp}.png"
    try:
        page.screenshot(path=os.path.join(screenshots_dir, filename))
        return filename
    except:
        return ""

# sign in page selectors
email_input_selector = "input#ap_email"
continue_button_selector = "input#continue"
password_input_selector = "input#ap_password"
sign_in_button_selector = "input#signInSubmit"
# keep hackers out page selectors
not_now_button_selector = "input#ap-account-fixup-phone-skip-link"

# home page selectors
sign_in_selector = 'div#nav-link-accountList > a'
product_selector = '[data-asin]:not([data-asin=""])'

# product page selectors
add_to_wishlist_button_selector = "input#add-to-wishlist-button-submit"
wishlist_name_input_selector = "input#list-name"
wishlist_submit_button_selector = "input#wl-redesigned-create-list"
reject_cookie_button_selector = "#sp-cc-rejectall-link"

# cancel prime page selectors
cancel_prime_button_selector = "#actions-cx-end-of-contract-cancel-button"

def sleep(page):
    page.wait_for_timeout(random.uniform(min_delay, max_delay))

# set up proxies
with open(proxies_filename) as f:
    proxies_lines = f.read().splitlines()
proxies = []
for line in proxies_lines:
    creds, proxy = line.split("@")
    username, password = creds.split(":")
    proxies.append({
        "username": username,
        "password": password,
        "server": proxy
    })
with open(accounts_filename) as f:
    accounts = [line.split() for line in f.read().splitlines()]

def sign_in(page, account, is_retry=False):
    try:
        log_step("sign_in", "started", f"Login for {account[0]}")
        page.goto(sign_in_url)
        sleep(page)
        page.wait_for_selector(email_input_selector)
        if not page.is_visible(email_input_selector):
            raise Exception("Email input not found")
        page.fill(email_input_selector, account[0])
        sleep(page)
        page.click(continue_button_selector)
        sleep(page)
        page.fill(password_input_selector, account[1])
        sleep(page)
        page.click(sign_in_button_selector)
        sleep(page)
        if page.is_visible(not_now_button_selector):
            page.click(not_now_button_selector)
            sleep(page)
        log_step("sign_in", "success", f"Signed in as {account[0]}")
        print("Signed in", account[0])
    except Exception as e:
        if not is_retry:
            log_step("sign_in", "retry", f"Retrying login for {account[0]}")
            print("Sign in failed, retrying...")
            return sign_in(page, account, True)
        else:
            screenshot = take_screenshot(page, "sign_in_error")
            log_step("sign_in", "failed", f"Login failed for {account[0]}", str(e), screenshot)
            print("Sign in retrying failed, giving up...")
            raise e


def browse_products(page):
    try:
        log_step("browse_products", "started", f"Browsing {products_to_browse} products")
        page.goto(page_url)
        sleep(page)
        if not page.wait_for_selector(product_selector):
            raise Exception("Products not found")
        
        products = [ urljoin(base_url, '/dp/'+product.get_attribute("data-asin")) for product in random.sample( page.query_selector_all(product_selector), products_to_browse)]
        print(products)
        product_indices = random.sample(range(products_to_browse), products_to_add)
        
        for i, product in enumerate(products):
            page.goto(product)
            sleep(page)
            product_code = product.split('/dp/')[1].split('/')[0].split('?')[0]
            log_step("browse_products", "browsing", f"Product {product_code}")
            print(f"Browsing product {product_code}")
            if i in product_indices:
                if page.is_visible(reject_cookie_button_selector):
                    page.click(reject_cookie_button_selector)
                    sleep(page)
                page.click(add_to_wishlist_button_selector)
                sleep(page)
                if page.get_by_role("span", name="This item was already in"):
                    log_step("wishlist", "skipped", f"Item {product_code} already in wishlist")
                    print(f"Item {product_code} already in wishlist")
                    continue
                else:
                    log_step("wishlist", "success", f"Item {product_code} added to wishlist")
                    print(f"Item {product_code} added to wishlist")
                page.fill(wishlist_name_input_selector, wishlist_name)
                sleep(page)
                page.click(wishlist_submit_button_selector)
                sleep(page)
        
        log_step("browse_products", "completed", f"Browsed {products_to_browse} products")
    except Exception as e:
        screenshot = take_screenshot(page, "browse_products_error")
        log_step("browse_products", "error", f"Browsing failed", str(e), screenshot)
        raise e

def cancel_prime(page):
    try:
        log_step("cancel_prime", "started", "Cancelling Prime")
        page.goto(prime_cancel_url)
        sleep(page)
        if not page.is_visible(cancel_prime_button_selector):
            log_step("cancel_prime", "skipped", "No Prime found")
            print("No Prime found")
            return
        page.click(cancel_prime_button_selector)
        sleep(page)
        log_step("cancel_prime", "success", "Prime cancelled")
        print("Prime cancelled")
    except Exception as e:
        screenshot = take_screenshot(page, "cancel_prime_error")
        log_step("cancel_prime", "error", f"Prime cancellation failed", str(e), screenshot)
        raise e

for account, proxy in zip(accounts, proxies):
    try:
        log_step("bot_start", "started", f"Starting bot for {account[0]}")
        with sync_playwright() as p:
            browser = p.chromium.launch(headless=False, proxy=proxy)
            page = browser.new_page()
            
            # sign in
            sign_in(page, account)
            
            # browse products
            browse_products(page)

            # cancel prime
            cancel_prime(page)
            
            log_step("bot_execution", "completed", f"All tasks done for {account[0]}")
    except Exception as e:
        log_step("bot_execution", "error", f"Bot failed for {account[0]}", str(e))
        print(f"Error processing account {account[0]}: {e}")
        