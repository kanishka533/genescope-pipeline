import os
from pathlib import Path

import pytest
from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.webdriver.support.ui import WebDriverWait

PACKAGE = "com.genescope.pipeline"
REPORTS = Path("qa/reports/screenshots")
REPORTS.mkdir(parents=True, exist_ok=True)


@pytest.fixture
def driver(request):
    options = UiAutomator2Options()
    options.platform_name = "Android"
    options.automation_name = "UiAutomator2"
    options.device_name = "Android Emulator"
    options.app = os.path.abspath(
        "frontend/android/app/build/outputs/apk/debug/app-debug.apk"
    )
    options.app_package = PACKAGE
    options.app_activity = ".MainActivity"
    options.auto_grant_permissions = True
    options.new_command_timeout = 120

    session = webdriver.Remote(
        "http://127.0.0.1:4723",
        options=options
    )

    yield session

    session.save_screenshot(
        str(REPORTS / f"{request.node.name}.png")
    )
    session.quit()


def wait_for_text(driver, text):
    return WebDriverWait(driver, 60).until(
        lambda d: text.lower() in d.page_source.lower()
    )


def test_application_launch(driver):
    assert driver.current_package == PACKAGE


def test_application_activity(driver):
    assert "MainActivity" in driver.current_activity


@pytest.mark.parametrize("text", [
    "GeneScope",
    "Welcome back",
    "Email address",
    "Password",
    "Sign In",
])
def test_login_screen(driver, text):
    assert wait_for_text(driver, text)


def test_webview_available(driver):
    elements = WebDriverWait(driver, 60).until(
        lambda d: d.find_elements(
            AppiumBy.CLASS_NAME,
            "android.webkit.WebView"
        )
    )
    assert len(elements) > 0


def test_screen_dimensions(driver):
    size = driver.get_window_size()
    assert size["width"] > 0
    assert size["height"] > 0


def test_application_background_resume(driver):
    driver.background_app(3)
    assert wait_for_text(driver, "GeneScope")


def test_application_relaunch(driver):
    driver.terminate_app(PACKAGE)
    driver.activate_app(PACKAGE)
    assert wait_for_text(driver, "GeneScope")