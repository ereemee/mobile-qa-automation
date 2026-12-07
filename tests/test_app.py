import pytest

from conftest import APP_PACKAGE
from pages.products_page import ProductsPage


@pytest.mark.smoke
def test_app_launches(driver):
    """앱이 실행되고 현재 화면이 샘플 앱인지 확인"""
    assert driver.current_package == APP_PACKAGE


@pytest.mark.smoke
def test_open_product_detail(driver):
    """첫 번째 상품을 눌러 상세 화면의 장바구니 버튼이 보이는지 확인"""
    page = ProductsPage(driver)
    assert len(page.wait_for_products()) > 0, "상품 목록이 비어 있음"
    page.open_first_product()
    assert page.add_to_cart_button().is_displayed()


@pytest.mark.smoke
def test_add_to_cart(driver):
    """상품을 장바구니에 담으면 뱃지 숫자가 1 늘어나는지 확인"""
    page = ProductsPage(driver).open_first_product()
    before = page.add_to_cart()
    assert page.get_cart_count() == before + 1
