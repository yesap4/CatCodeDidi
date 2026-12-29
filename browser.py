from playwright.sync_api import sync_playwright
from playwright.sync_api import Page, TimeoutError as PlaywrightTimeoutError
from urllib.parse import quote_plus
# import speech_recognition as sr


    
    






def open_website(search_keyword: str):
    def check_captcha_page(url):
        if "sorry" in url.lower():
            print(
                "Captcha detected. Please solve it manually in the browser, "
                "then press Enter here."
            )
            input()
    def redirect_notice_verify(page: Page, timeout: int = 5_000) -> bool:
  

        try:
            page.get_by_text("Redirect Notice", exact=True).first.wait_for(
                state="visible", timeout=timeout
            )
            page.locator('a[href]:visible').first.click()
            return True
        except PlaywrightTimeoutError:
            return False
    

    
    search_page_url = f"https://www.google.com/search?q={quote_plus(search_keyword)}&btnI=1"

    with sync_playwright() as play:
        browser = play.chromium.launch(headless=False)
        context = browser.new_context()
        global page
        page = context.new_page()
        page.goto(search_page_url)
        check_captcha_page(page.url)

        page.wait_for_load_state("domcontentloaded")

        if "google.com" in page.url and not redirect_notice_verify(page):
            try:
                page.locator("h3").first.click(timeout=15000)
            except PlaywrightTimeoutError:
                print("Couldn't Find Search Result")
                return None

        try:
            page.wait_for_url(
                lambda u: "google.com/search" not in u and "google.com/url" not in u,
                timeout=15000,
            )
        except PlaywrightTimeoutError:
            print("Website open nahi hui")
            return None

        return page.url