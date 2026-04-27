import os

import pytest
from dotenv import load_dotenv
from selenium import webdriver
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.remote.webdriver import WebDriver


load_dotenv()


def _truthy(value: str | None) -> bool:
    return str(value).lower() in {"1", "true", "yes", "y"}


def _local_chrome() -> WebDriver:
    options = ChromeOptions()
    options.add_argument("--start-maximized")
    options.add_argument("--disable-notifications")
    options.add_argument("--disable-blink-features=AutomationControlled")

    if _truthy(os.getenv("HEADLESS")):
        options.add_argument("--headless=new")
        options.add_argument("--window-size=1440,1000")

    return webdriver.Chrome(options=options)


def _lambdatest_chrome(request: pytest.FixtureRequest) -> WebDriver:
    username = os.environ["LT_USERNAME"]
    access_key = os.environ["LT_ACCESS_KEY"]

    options = ChromeOptions()
    options.browser_version = os.getenv("LT_BROWSER_VERSION", "latest")
    options.platform_name = os.getenv("LT_PLATFORM", "Windows 11")
    options.set_capability(
        "LT:Options",
        {
            "build": os.getenv("LT_BUILD", "Amazon device cart tests"),
            "name": request.node.name,
            "project": "testmu-automation-assignment",
            "selenium_version": "4.27.1",
            "w3c": True,
            "video": True,
            "network": True,
            "console": True,
            "timezone": "Kolkata",
            "buildTags": ["pytest", "selenium", "parallel"],
        },
    )

    grid_url = f"https://{username}:{access_key}@hub.lambdatest.com/wd/hub"
    return webdriver.Remote(command_executor=grid_url, options=options)


@pytest.fixture
def driver(request: pytest.FixtureRequest) -> WebDriver:
    use_lambdatest = _truthy(os.getenv("USE_LAMBDATEST"))
    browser = _lambdatest_chrome(request) if use_lambdatest else _local_chrome()
    browser.set_page_load_timeout(60)
    browser.implicitly_wait(0)

    yield browser

    if use_lambdatest:
        status = "passed" if not hasattr(request.node, "rep_call") or request.node.rep_call.passed else "failed"
        browser.execute_script(f"lambda-status={status}")

    browser.quit()


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item: pytest.Item, call: pytest.CallInfo):
    outcome = yield
    report = outcome.get_result()
    setattr(item, f"rep_{report.when}", report)
