import pytest

from tests.pages.amazon_page import AmazonPage


@pytest.mark.amazon
def test_search_iphone_add_to_cart_and_print_price(driver):
    amazon = AmazonPage(driver)

    amazon.open()
    amazon.search("iPhone")
    product = amazon.open_first_result_with_price()
    amazon.add_current_product_to_cart()

    print(f"iPhone device: {product.name}")
    print(f"iPhone device price: {product.price}")


@pytest.mark.amazon
def test_search_galaxy_add_to_cart_and_print_price(driver):
    amazon = AmazonPage(driver)

    amazon.open()
    amazon.search("Galaxy device")
    product = amazon.open_first_result_with_price()
    amazon.add_current_product_to_cart()

    print(f"Galaxy device: {product.name}")
    print(f"Galaxy device price: {product.price}")
