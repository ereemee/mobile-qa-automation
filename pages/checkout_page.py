"""
결제 흐름 Page Object.
상품 담기 → 장바구니 → 배송지 → 결제 정보 → 주문 완료까지를 한 곳에서 관리한다.
"""

from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import TimeoutException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from locators import (
    ADDRESS1_ID,
    CARD_NAME_ID,
    CARD_NUMBER_ID,
    CART_ICON_ID,
    CART_LIST_ID,
    CITY_ID,
    COUNTRY_ID,
    CVV_ID,
    EXPIRATION_ID,
    FULL_NAME_ID,
    PROCEED_ID,
    TO_PAYMENT_ID,
    ZIP_ID,
)
from pages.base_page import BasePage
from pages.products_page import ProductsPage
from testdata import PAYMENT, SHIPPING

PLACE_ORDER = (AppiumBy.ANDROID_UIAUTOMATOR, 'new UiSelector().text("Place Order")')
CHECKOUT_COMPLETE = (
    AppiumBy.ANDROID_UIAUTOMATOR,
    'new UiSelector().textContains("Checkout Complete")',
)


class CheckoutPage(BasePage):
    def add_first_product_and_checkout(self):
        """첫 상품 담기 → 장바구니 → Proceed To Checkout"""
        # 상품 열기·담기·뱃지 +1 대기는 ProductsPage 재사용
        ProductsPage(self.driver).open_first_product().add_to_cart()
        # 뱃지가 바뀐 직후 장바구니 아이콘을 바로 못 찾는 경우가 있어 클릭 가능할 때까지 대기
        self.wait.until(EC.element_to_be_clickable((AppiumBy.ID, CART_ICON_ID))).click()
        self.wait.until(EC.visibility_of_element_located((AppiumBy.ID, CART_LIST_ID)))
        self.wait.until(EC.element_to_be_clickable((AppiumBy.ID, PROCEED_ID))).click()
        return self

    def scroll_to_text(self, text):
        """키보드를 내리고, 화면을 스크롤해서 text 요소를 돌려준다"""
        if self.driver.is_keyboard_shown():
            self.driver.hide_keyboard()
        return self.driver.find_element(
            AppiumBy.ANDROID_UIAUTOMATOR,
            "new UiScrollable(new UiSelector().scrollable(true))"
            f'.scrollIntoView(new UiSelector().text("{text}"))',
        )

    def wait_for_shipping(self, timeout=None):
        """배송지 입력 화면(Full Name 입력란)이 보일 때까지 기다린다.
        로그인 직후처럼 화면 전환이 느릴 때는 timeout(초)을 늘려서 쓴다"""
        wait = WebDriverWait(self.driver, timeout) if timeout else self.wait
        return wait.until(EC.visibility_of_element_located((AppiumBy.ID, FULL_NAME_ID)))

    def fill_shipping(self, shipping=SHIPPING):
        self.wait.until(EC.element_to_be_clickable((AppiumBy.ID, FULL_NAME_ID))).send_keys(
            shipping["full_name"]
        )
        self.driver.find_element(AppiumBy.ID, ADDRESS1_ID).send_keys(shipping["address1"])
        self.driver.find_element(AppiumBy.ID, CITY_ID).send_keys(shipping["city"])
        self.driver.find_element(AppiumBy.ID, ZIP_ID).send_keys(shipping["zip"])
        self.driver.find_element(AppiumBy.ID, COUNTRY_ID).send_keys(shipping["country"])
        return self

    def tap_to_payment(self):
        self.scroll_to_text("To Payment")
        self.driver.find_element(AppiumBy.ID, TO_PAYMENT_ID).click()
        return self

    def wait_for_payment(self):
        return self.wait.until(EC.visibility_of_element_located((AppiumBy.ID, CARD_NUMBER_ID)))

    def is_payment_shown(self, timeout=3):
        """결제 정보 화면(카드 번호 입력란)이 timeout초 안에 나타나면 True"""
        try:
            WebDriverWait(self.driver, timeout).until(
                EC.visibility_of_element_located((AppiumBy.ID, CARD_NUMBER_ID))
            )
            return True
        except TimeoutException:
            return False

    def fill_payment(self, payment=PAYMENT):
        self.wait.until(EC.element_to_be_clickable((AppiumBy.ID, CARD_NAME_ID))).send_keys(
            payment["name"]
        )
        self.driver.find_element(AppiumBy.ID, CARD_NUMBER_ID).send_keys(payment["card_number"])
        self.driver.find_element(AppiumBy.ID, EXPIRATION_ID).send_keys(payment["expiration"])
        self.driver.find_element(AppiumBy.ID, CVV_ID).send_keys(payment["cvv"])
        return self

    def tap_review_order(self):
        """Review Order 버튼만 누른다 (필수값 검증용)"""
        self.scroll_to_text("Review Order").click()
        return self

    def go_to_review_order(self):
        """Review Order를 누르고 주문 확인 화면(Place Order 버튼)이 보일 때까지 기다린다"""
        self.scroll_to_text("Review Order").click()
        self.wait.until(EC.visibility_of_element_located(PLACE_ORDER))
        return self

    def has_text(self, text, timeout=5):
        """화면에 text를 포함한 요소가 timeout초 안에 있으면 True"""
        locator = (AppiumBy.ANDROID_UIAUTOMATOR, f'new UiSelector().textContains("{text}")')
        try:
            WebDriverWait(self.driver, timeout).until(EC.presence_of_element_located(locator))
            return True
        except TimeoutException:
            return False

    def place_order(self):
        self.go_to_review_order()
        self.wait.until(EC.element_to_be_clickable(PLACE_ORDER)).click()

    def is_checkout_complete(self):
        return self.wait.until(EC.visibility_of_element_located(CHECKOUT_COMPLETE)).is_displayed()

    def is_review_order_shown(self, timeout=3):
        """Place Order 버튼(주문 확인 화면)이 timeout초 안에 나타나면 True"""
        try:
            WebDriverWait(self.driver, timeout).until(EC.visibility_of_element_located(PLACE_ORDER))
            return True
        except TimeoutException:
            return False
