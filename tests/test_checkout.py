import pytest
from appium.webdriver.common.appiumby import AppiumBy

from locators import CARD_NUMBER_ID, FULL_NAME_ERROR_ID, LOGIN_BTN_ID, TO_PAYMENT_ID
from pages.checkout_page import CheckoutPage
from pages.login_page import LoginPage
from pages.products_page import ProductsPage
from testdata import MSG_FULL_NAME_REQUIRED, PAYMENT, SHIPPING, VALID_USER

SHIPPING_FIELDS = ["full_name", "address1", "city", "zip", "country"]
PAYMENT_FIELDS = ["name", "card_number", "expiration", "cvv"]
REVIEW_FIELDS = ["full_name", "address1", "city", "country"]


def go_to_shipping(driver):
    """비로그인 상태로 결제를 진행하고, 나타난 로그인 화면에서 로그인까지 한다"""
    page = CheckoutPage(driver).add_first_product_and_checkout()
    # 느린 에뮬레이터에서 장바구니 → 로그인 화면 전환이 20초를 넘길 때가 있어 30초로 늘림
    LoginPage(driver, timeout=30).login(VALID_USER["username"], VALID_USER["password"])
    # 로그인 → 배송지 화면 전환도 느릴 수 있어 30초까지 기다린 뒤 돌려준다
    page.wait_for_shipping(timeout=30)
    return page


@pytest.mark.smoke
def test_checkout_requires_login(driver):
    """비로그인 상태로 결제를 진행하면 로그인 후 배송지 입력 화면으로 이동하는지 확인"""
    page = go_to_shipping(driver)
    assert page.wait_for_shipping().is_displayed()


def test_checkout_when_logged_in(driver):
    """로그인 상태로 결제를 진행하면 로그인 화면 없이 배송지 입력 화면으로 이동하는지 확인"""
    login_page = LoginPage(driver).open_from_menu()
    login_page.login(VALID_USER["username"], VALID_USER["password"])
    ProductsPage(driver).wait_for_products()

    page = CheckoutPage(driver).add_first_product_and_checkout()
    assert page.wait_for_shipping().is_displayed()
    # 로그인 화면을 거치지 않았는지 확인
    assert not driver.find_elements(AppiumBy.ID, LOGIN_BTN_ID)


@pytest.mark.regression
def test_shipping_required_fields(driver):
    """배송지를 비우고 To Payment를 누르면 필수값 에러가 보이는지 확인"""
    page = go_to_shipping(driver)
    page.wait_for_shipping()
    page.tap_to_payment()

    # 에러 TextView는 처음엔 invisible일 수 있으므로 visibility로 기다림
    assert page.error_text(FULL_NAME_ERROR_ID) == MSG_FULL_NAME_REQUIRED
    # 결제 정보 화면으로 넘어가지 않았는지도 확인
    assert not driver.find_elements(AppiumBy.ID, CARD_NUMBER_ID)


@pytest.mark.regression
@pytest.mark.parametrize("field", SHIPPING_FIELDS)
def test_shipping_field_required(driver, field):
    """배송지 필드를 하나씩 비우고 To Payment를 누르면 결제 정보 화면으로 넘어가지 않는지 확인"""
    page = go_to_shipping(driver)
    page.wait_for_shipping()
    page.fill_shipping({**SHIPPING, field: ""}).tap_to_payment()

    assert not page.is_payment_shown(), f"{field}를 비웠는데 결제 정보 화면으로 넘어감"
    # 스크롤 때문에 Full Name 입력란은 화면 밖일 수 있으므로 To Payment 버튼으로 확인
    assert driver.find_elements(AppiumBy.ID, TO_PAYMENT_ID)


def test_shipping_to_payment(driver):
    """배송지를 입력하고 To Payment를 누르면 결제 정보 화면으로 이동하는지 확인"""
    page = go_to_shipping(driver)
    page.fill_shipping().tap_to_payment()
    assert page.wait_for_payment().is_displayed()


@pytest.mark.smoke
def test_checkout_complete(driver):
    """결제 정보를 입력하고 주문하면 Checkout Complete 화면이 보이는지 확인"""
    page = go_to_shipping(driver)
    page.fill_shipping().tap_to_payment().fill_payment().place_order()
    assert page.is_checkout_complete()


@pytest.mark.regression
@pytest.mark.parametrize("field", PAYMENT_FIELDS)
def test_payment_required_fields(driver, field):
    """결제 정보 필드를 하나씩 비우고 Review Order를 누르면 주문 확인 화면으로 안 넘어가는지 확인"""
    page = go_to_shipping(driver)
    page.fill_shipping().tap_to_payment().wait_for_payment()
    page.fill_payment({**PAYMENT, field: ""}).tap_review_order()

    # 카드 번호는 에러 문구 없이 입력란 테두리만 빨갛게 표시됨
    # → 주문 확인 화면으로 넘어가지 않고 결제 정보 화면에 남아 있는지로 검증
    assert not page.is_review_order_shown(), f"{field}를 비웠는데 주문 확인 화면으로 넘어감"
    assert page.wait_for_payment().is_displayed()


@pytest.mark.regression
def test_review_order_shows_entered_info(driver):
    """배송지·결제 정보를 입력하고 Review Order를 누르면
    입력한 배송지가 주문 확인 화면에 보이는지 확인"""
    page = go_to_shipping(driver)
    page.fill_shipping().tap_to_payment().wait_for_payment()
    page.fill_payment().go_to_review_order()

    for key in REVIEW_FIELDS:
        value = SHIPPING[key]
        assert page.has_text(value), f"주문 확인 화면에 {key}({value})가 보이지 않음"
