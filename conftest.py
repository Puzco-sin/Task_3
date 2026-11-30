import os
import uuid

import allure
import pytest
import requests
from selenium import webdriver

from data import BROWSERS, BROWSER_WINDOW_SIZE, TEST_PASSWORD, TEST_USER_NAME
from urls import API_URL


@pytest.fixture(params=BROWSERS)
def driver(request):
    if request.param == "chrome":
        options = webdriver.ChromeOptions()
        options.add_argument(f"--window-size={BROWSER_WINDOW_SIZE}")
        browser = webdriver.Chrome(options=options)
    else:
        options = webdriver.FirefoxOptions()
        browser = webdriver.Firefox(options=options)

    browser.implicitly_wait(3)
    yield browser
    browser.quit()


@pytest.fixture
def account():
    email = os.getenv("STELLAR_EMAIL")
    password = os.getenv("STELLAR_PASSWORD")

    if email and password:
        return email, password

    unique = uuid.uuid4().hex
    email = f"qa_{unique}@example.com"
    password = TEST_PASSWORD
    response = requests.post(
        f"{API_URL}/auth/register",
        json={"email": email, "password": password, "name": TEST_USER_NAME},
        timeout=15,
    )
    response.raise_for_status()
    token = response.json()["accessToken"]

    yield email, password

    requests.delete(
        f"{API_URL}/auth/user",
        headers={"Authorization": token},
        timeout=15,
    )


@pytest.hookimpl(hookwrapper=True)
def pytest_runtest_makereport(item, call):
    outcome = yield
    report = outcome.get_result()
    if report.when == "call" and report.failed:
        browser = item.funcargs.get("driver")
        if browser:
            allure.attach(
                browser.get_screenshot_as_png(),
                name="Screenshot",
                attachment_type=allure.attachment_type.PNG,
            )
