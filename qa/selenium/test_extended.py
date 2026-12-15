import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait

from conftest import BASE_URL


def open_form(driver, register=False):
    driver.get(BASE_URL)

    WebDriverWait(driver, 30).until(
        lambda d: d.find_elements(By.CSS_SELECTOR, ".auth-card")
    )

    if register:
        driver.find_element(
            By.CSS_SELECTOR, ".auth-switch button"
        ).click()

    return driver


VALID_EMAILS = [
    "user@example.com",
    "john.doe@example.com",
    "user+tag@example.com",
    "user123@example.org",
    "test_user@example.net",
    "a@example.com",
    "USER@example.com",
    "user@sub.example.com",
    "user-name@example.com",
    "123@example.com",
    "test@domain.co.in",
    "student@college.edu",
    "admin@company.org",
    "first.last@domain.net",
    "bioinformatics@example.com",
    "qa@example.io",
    "sample@domain.dev",
    "user99@example.co",
    "test.name@example.info",
    "genescope@example.com",
]

INVALID_EMAILS = [
    "plainaddress",
    "@example.com",
    "user@",
    "user@@example.com",
    "user name@example.com",
    "user@example..com",
    "user@.com",
    "user@example.",
    "user@example com",
    "user@-example.com",
    "user@example-.com",
    "user@exam_ple.com",
    "user@example/com",
    "user@example:com",
    "user@example,com",
    "user@example;com",
    "user@example#com",
    "user@example!com",
    "user@example?com",
    "",
]


@pytest.mark.parametrize("register", [False, True])
@pytest.mark.parametrize("email", VALID_EMAILS)
def test_valid_email_formats(driver, register, email):
    open_form(driver, register)

    field = driver.find_element(
        By.CSS_SELECTOR,
        'input[placeholder="Email address"]'
    )

    field.send_keys(email)

    assert driver.execute_script(
        "return arguments[0].checkValidity();",
        field
    )


@pytest.mark.parametrize("register", [False, True])
@pytest.mark.parametrize("email", INVALID_EMAILS)
def test_invalid_email_formats(driver, register, email):
    open_form(driver, register)

    field = driver.find_element(
        By.CSS_SELECTOR,
        'input[placeholder="Email address"]'
    )

    if email:
        field.send_keys(email)

    assert not driver.execute_script(
        "return arguments[0].checkValidity();",
        field
    )