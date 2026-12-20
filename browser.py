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

        if "google.com" not in page.url:
            print("Successfully Opened new tab!!")
            page.wait_for_timeout(10000)
        else:
            if redirect_notice_verify(page):
                page.wait_for_load_state("domcontentloaded")
                print("Successfully Opened new tab!!")
                page.wait_for_timeout(10000)
            else:
                try:
                    page.wait_for_selector("h3", timeout=15000)
                    first_link = page.locator("h3").first
                    first_link.click()
                    print("Successfully Opened new tab!!")
                    page.wait_for_timeout(10000)

                except Exception:
                    print("Couldn't Find Search Result")

