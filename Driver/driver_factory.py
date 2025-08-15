from selenium import webdriver
from selenium.webdriver.chrome.service import Service


class DriverFactory:
    def __init__(self, browser='chrome'):
        self.browser = browser.lower()

    def create_driver(self):
        if self.browser == 'chrome':
            options = webdriver.ChromeOptions()
            options.add_argument("--start-maximized")

            # ✅ Đường dẫn chính xác đến file chromedriver
            service = Service(r"C:\Users\it\Downloads\chromedriver-win32\chromedriver-win32\chromedriver.exe")

            return webdriver.Chrome(service=service, options=options)
        else:
            raise Exception(f"{self.browser} is not supported")
