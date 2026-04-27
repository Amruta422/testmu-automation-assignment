from __future__ import annotations

from dataclasses import dataclass

from selenium.common.exceptions import NoSuchElementException, StaleElementReferenceException, TimeoutException
from selenium.webdriver.common.by import By
from selenium.webdriver.common.keys import Keys
from selenium.webdriver.remote.webdriver import WebDriver
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait


@dataclass(frozen=True)
class ProductSummary:
    name: str
    price: str


class AmazonPage:
    URL = "https://www.amazon.com/"

    def __init__(self, driver: WebDriver, timeout: int = 25) -> None:
        self.driver = driver
        self.wait = WebDriverWait(driver, timeout)

    def open(self) -> None:
        self.driver.get(self.URL)
        self._fail_fast_on_blocker()
        self.wait.until(EC.visibility_of_element_located((By.ID, "twotabsearchtextbox")))

    def search(self, query: str) -> None:
        search_box = self.wait.until(EC.element_to_be_clickable((By.ID, "twotabsearchtextbox")))
        search_box.clear()
        search_box.send_keys(query)
        search_box.send_keys(Keys.ENTER)
        self._fail_fast_on_blocker()
        self.wait.until(EC.presence_of_element_located((By.CSS_SELECTOR, "div.s-main-slot")))

    def open_first_result_with_price(self) -> ProductSummary:
        results = self.wait.until(
            EC.presence_of_all_elements_located(
                (By.CSS_SELECTOR, "div.s-main-slot div[data-component-type='s-search-result']")
            )
        )

        product: ProductSummary | None = None
        title_link = None
        for result in results:
            try:
                if not result.find_elements(By.CSS_SELECTOR, ".a-price"):
                    continue

                title_link = self._title_link(result)
                name = self._title_text(result, title_link)
                price = self._price_text(result)
                if name and price:
                    product = ProductSummary(name=name, price=price)
                    break
            except (NoSuchElementException, StaleElementReferenceException):
                continue

        if product is None or title_link is None:
            raise AssertionError("Could not find an Amazon search result with a price and product title link.")

        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", title_link)
        title_link.click()
        self._fail_fast_on_blocker()
        self.wait.until(EC.presence_of_element_located((By.ID, "productTitle")))

        return product

    def add_current_product_to_cart(self) -> None:
        add_to_cart = self.wait.until(EC.element_to_be_clickable((By.ID, "add-to-cart-button")))
        self.driver.execute_script("arguments[0].scrollIntoView({block: 'center'});", add_to_cart)
        add_to_cart.click()

        self.wait.until(
            EC.any_of(
                EC.presence_of_element_located((By.ID, "NATC_SMART_WAGON_CONF_MSG_SUCCESS")),
                EC.presence_of_element_located((By.CSS_SELECTOR, "span.a-size-medium-plus.a-color-base.sw-atc-text")),
                EC.presence_of_element_located((By.ID, "attachDisplayAddBaseAlert")),
            )
        )

    def _price_text(self, root) -> str:
        whole = root.find_element(By.CSS_SELECTOR, ".a-price .a-price-whole").text.strip().replace("\n", "")
        fraction_elements = root.find_elements(By.CSS_SELECTOR, ".a-price .a-price-fraction")
        fraction = fraction_elements[0].text.strip() if fraction_elements else "00"
        return f"${whole}.{fraction}"

    def _title_link(self, result):
        selectors = (
            "h2 a",
            "a.a-link-normal:has(h2)",
            "a.a-link-normal[href*='/dp/']",
            "a.a-link-normal[href*='/gp/product/']",
        )
        for selector in selectors:
            links = [link for link in result.find_elements(By.CSS_SELECTOR, selector) if link.get_attribute("href")]
            if links:
                return links[0]

        raise NoSuchElementException("No product title link found in result.")

    def _title_text(self, result, title_link) -> str:
        title_elements = result.find_elements(By.CSS_SELECTOR, "h2 span")
        if title_elements:
            return title_elements[0].text.strip()

        return title_link.text.strip() or (title_link.get_attribute("aria-label") or "").strip()

    def _fail_fast_on_blocker(self) -> None:
        try:
            WebDriverWait(self.driver, 3).until(
                EC.any_of(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "form[action*='validateCaptcha']")),
                    EC.presence_of_element_located((By.ID, "captchacharacters")),
                )
            )
        except TimeoutException:
            return

        raise AssertionError("Amazon showed a CAPTCHA or bot-check page. Retry later or run on LambdaTest.")
