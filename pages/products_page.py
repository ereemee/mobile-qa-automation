"""
상품 목록·상세·장바구니 뱃지 Page Object.
첫 상품 열기, 장바구니 담기, 뱃지 숫자 읽기를 한 곳에서 관리한다.
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import WebDriverException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from locators import ADD_TO_CART_ID, CART_BADGE_ID, PRODUCT_ID
from pages.base_page import BasePage


class ProductsPage(BasePage):
    def wait_for_products(self, timeout=30):
        """상품 목록이 나타날 때까지 기다렸다가 상품 요소 목록을 돌려준다.
        로그인 직후처럼 목록이 늦게 그려지거나 AccessibilityNodeInfo 타임아웃이
        잠깐 나도 바로 실패하지 않고 timeout초 동안 다시 시도한다 (restart_app과 같은 방식)"""
        return WebDriverWait(self.driver, timeout, ignored_exceptions=[WebDriverException]).until(
            EC.presence_of_all_elements_located((AppiumBy.ID, PRODUCT_ID)),
            message=f"상품 목록이 {timeout}초 안에 나타나지 않음",
        )

    def open_first_product(self):
        """첫 번째 상품을 눌러 상세 화면으로 이동한다"""
        self.wait_for_products()[0].click()
        return self

    def add_to_cart_button(self):
        """상세 화면의 Add To Cart 버튼이 보일 때까지 기다렸다가 돌려준다"""
        return self.wait.until(EC.visibility_of_element_located((AppiumBy.ID, ADD_TO_CART_ID)))

    def get_cart_count(self):
        """장바구니 뱃지 숫자를 읽는다. 뱃지가 없거나 text가 비어 있으면 0"""
        badges = self.driver.find_elements(AppiumBy.ID, CART_BADGE_ID)
        if not badges or not badges[0].text.strip():
            return 0
        return int(badges[0].text)

    def add_to_cart(self):
        """Add To Cart를 누르고, 뱃지 숫자가 1 늘어날 때까지 기다린다 (int('') 방지)"""
        before = self.get_cart_count()
        self.wait.until(EC.element_to_be_clickable((AppiumBy.ID, ADD_TO_CART_ID))).click()
        self.wait.until(lambda d: self.get_cart_count() == before + 1)
        return before
