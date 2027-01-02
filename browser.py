from concurrent.futures import ThreadPoolExecutor # Brings in a helper system to run browser tasks in the background
from urllib.parse import quote_plus

from playwright.sync_api import Page, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError

# playwright  will always work  on this  one thread only
executor = ThreadPoolExecutor(max_workers=1) # Keeps just 1 helper so tasks wait in line instead of clashing
playwright = None # Empty slot for the Playwright engine (not started yet)
browser = None # Empty slot for the Chromium browser window
context = None # Empty slot for the browser session (cookies, logins, history)


def new_page(): # Opens a browser if needed and returns a fresh tab
    global playwright, browser, context # Allows this function to update the shared empty slots above @local
    if playwright is None: # Starts the Playwright engine only if it has not been started yet
        playwright = sync_playwright().start()
    if browser is None or not browser.is_connected(): # Checks if the browser is closed or disconnected
        browser = playwright.chromium.launch(headless=False) # Opens a visible Chromium browser window on screen
        context = browser.new_context() # Creates a clean, fresh browsing session
    return context.new_page() # Opens and returns a new tab inside that session


def click_redirect_notice(page: Page) -> bool: # Helper placeholder to click a redirect pop-up
    try:
        page.get_by_text("Redirect Notice", exact=True).first.wait_for(
            state="visible", timeout=5000
        )
        page.locator("a[href]:visible").first.click()
        return True
    except PlaywrightTimeoutError:
        return False


def navigate(search_keyword: str):
    page = new_page()

    try:

        if "." in search_keyword and " " not in search_keyword: # Checks if the input looks like a website link (no spaces, has a dot)
            page.goto(f"https://{search_keyword}")
            return page.url

        page.goto(
            f"https://www.google.com/search?q={quote_plus(search_keyword)}&btnI=1"
        )

        if "/sorry/" in page.url:
            print("Captcha has Appeared. Please solve it manually!")
            page.wait_for_url( # Waits up to 5 minutes for the user to finish the CAPTCHA
                lambda url: "/sorry/" not in url,
                wait_until="domcontentloaded",
                timeout=300_000,
            )

        page.wait_for_load_state("domcontentloaded")

        if "google.com" in page.url and not click_redirect_notice(page):
            page.locator("h3").first.click(timeout=15000)

        page.wait_for_url(
            lambda url: "google.com/search" not in url and "google.com/url" not in url,
            timeout=15000,
        )
    except PlaywrightTimeoutError: # Catches slow-loading timeouts instead of crashing the program
        print("Website can't be opened successfully!!")
        return None

    return page.url


def open_website(search_keyword: str):
    return executor.submit(navigate, search_keyword).result() #  Sends the job to the 1 helper and waits for the result 