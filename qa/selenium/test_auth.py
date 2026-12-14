import pytest
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC


@pytest.fixture
def login_page(driver, base_url):
    driver.get(base_url)
    WebDriverWait(driver, 180).until(
        EC.visibility_of_element_located(
            (By.CSS_SELECTOR, ".auth-card")
        )
    )
    return driver


def test_001_website_loads(login_page):
    assert login_page.find_element(
        By.CLASS_NAME, "auth-page"
    ).is_displayed()


def test_002_brand_visible(login_page):
    assert "GeneScope" in login_page.find_element(
        By.CLASS_NAME, "auth-brand"
    ).text


def test_003_login_heading(login_page):
    assert "Welcome back!" in login_page.page_source


def test_004_email_field(login_page):
    assert login_page.find_element(
        By.CSS_SELECTOR, "input[type='email']"
    ).is_displayed()


def test_005_password_field(login_page):
    assert login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    ).is_displayed()


def test_006_sign_in_button(login_page):
    button = login_page.find_element(
        By.CLASS_NAME, "auth-submit"
    )
    assert button.text == "Sign In"
    assert button.is_enabled()


def test_007_email_required(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='email']"
    )
    assert field.get_property("required")


def test_008_password_required(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    )
    assert field.get_property("required")


def test_009_password_minimum_length(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    )
    assert field.get_property("minLength") == 8


def test_010_password_maximum_length(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    )
    assert field.get_property("maxLength") == 128


def test_011_invalid_email_validation(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='email']"
    )
    field.send_keys("invalid-email")
    assert not login_page.execute_script(
        "return arguments[0].checkValidity()", field
    )


def test_012_valid_email_validation(login_page):
    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='email']"
    )
    field.send_keys("qa@example.com")
    assert login_page.execute_script(
        "return arguments[0].checkValidity()", field
    )


def test_013_empty_form_validation(login_page):
    form = login_page.find_element(By.TAG_NAME, "form")
    assert not login_page.execute_script(
        "return arguments[0].checkValidity()", form
    )


def test_014_register_navigation(login_page):
    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()
    assert "Create account" in login_page.page_source


def test_015_registration_name_field(login_page):
    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()

    assert login_page.find_element(
        By.CSS_SELECTOR, "input[placeholder='Full name']"
    ).is_displayed()


def test_016_registration_button(login_page):
    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()

    assert login_page.find_element(
        By.CLASS_NAME, "auth-submit"
    ).text == "Create Account"


def test_017_return_to_login(login_page):
    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()

    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()

    assert "Welcome back!" in login_page.page_source


def test_018_password_cleared_on_switch(login_page):
    login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    ).send_keys("TestPassword123")

    login_page.find_element(
        By.CSS_SELECTOR, ".auth-switch button"
    ).click()

    field = login_page.find_element(
        By.CSS_SELECTOR, "input[type='password']"
    )
    assert field.get_attribute("value") == ""


def test_019_footer_visible(login_page):
    assert "GeneScope Pipeline 2.0" in login_page.find_element(
        By.CLASS_NAME, "auth-footer"
    ).text


def test_020_mobile_login_layout(login_page):
    login_page.set_window_size(390, 844)

    assert login_page.find_element(
        By.CLASS_NAME, "auth-submit"
    ).is_displayed()