"""
모든 Page Object의 부모 클래스.
driver·wait 준비와 에러 메시지 읽기처럼 화면마다 반복되는 동작을 한 곳에 모은다.
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


class BasePage:
    def __init__(self, driver, timeout=10):
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def error_text(self, error_id):
        """에러 TextView가 보일 때까지 기다렸다가 text를 돌려준다 (처음엔 invisible)"""
        return self.wait.until(EC.visibility_of_element_located((AppiumBy.ID, error_id))).text
