import pytest
import os
import json

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from page.login_page import LoginPageObject as LoginPage
from selenium.webdriver.chrome.options import Options


# Utility function to load test data
def load_test_data(filename):
    with open(filename, 'r', encoding='utf-8') as file:
        return json.load(file)

# Test scenarios data
try:
    test_scenarios = load_test_data('test_data.json')['login_scenarios']
except FileNotFoundError:
    test_scenarios = []

class TestLogin:
    def setup_class(cls):
        chrome_options = Options()
        cls.driver = webdriver.Chrome(
            service=Service(ChromeDriverManager().install()),
            options=chrome_options
        )
        cls.login_page = LoginPage(cls.driver)

    def teardown_class(cls):
        cls.driver.quit()

    # Helper function to take a screenshot
    def take_screenshot(self, filename):
        screenshots_dir = "screenshots"
        if not os.path.exists(screenshots_dir):
            os.makedirs(screenshots_dir)
        filepath = os.path.join(screenshots_dir, f"{filename}.png")
        self.driver.save_screenshot(filepath)
        print(f"Screenshot saved to: {filepath}")

    # Helper function to verify error message (Now in the correct class)
    def _verify_error_message(self, expected_message):
        error_message = self.login_page.get_error_message()
        assert expected_message in error_message

    def test_successful_login(self):
        self.driver.get("http://the-internet.herokuapp.com/login")
        self.login_page.enter_username("tomsmith")
        self.login_page.enter_password("SuperSecretPassword!")
        self.login_page.click_login()
        
        wait = WebDriverWait(self.driver, 10)
        wait.until(EC.url_contains("secure"))
        assert "secure" in self.driver.current_url

    def test_successful_logout(self):
        self.driver.get("http://the-internet.herokuapp.com/secure")
        logout_button = (By.CSS_SELECTOR, "a.button.secondary.radius")
        wait = WebDriverWait(self.driver, 10)
        wait.until(EC.element_to_be_clickable(logout_button))
        self.driver.find_element(*logout_button).click()

        wait.until(EC.url_contains("login"))
        assert "login" in self.driver.current_url

    def test_failed_login_wrong_password(self):
        self.driver.get("http://the-internet.herokuapp.com/login")
        self.login_page.enter_username("tomsmith")
        self.login_page.enter_password("wrong_password")
        self.login_page.click_login()
        # Correctly calling the helper function from `self`
        self._verify_error_message("Your password is invalid!")

    def test_failed_login_with_empty_password(self):
        self.driver.get("http://the-internet.herokuapp.com/login")
        self.login_page.enter_username("tomsmith")
        self.login_page.enter_password("")
        self.login_page.click_login()
        # Correctly calling the helper function from `self`
        self._verify_error_message("Your password is invalid!")

    def test_failed_login_with_empty_username(self):
        self.driver.get("http://the-internet.herokuapp.com/login")
        self.login_page.enter_username("")
        self.login_page.enter_password("SuperSecretPassword!")
        self.login_page.click_login()
        # Correctly calling the helper function from `self`
        self._verify_error_message("Your username is invalid!")
    
    @pytest.mark.parametrize("scenario", test_scenarios)
    def test_login_scenarios(self, scenario):
        self.driver.get("http://the-internet.herokuapp.com/login")
        self.login_page.enter_username(scenario['username'])
        self.login_page.enter_password(scenario['password'])
        self.login_page.click_login()

        if scenario['case_type'] == "positive":
            wait = WebDriverWait(self.driver, 10)
            wait.until(EC.url_contains(scenario['expected_url_part']))
            assert scenario['expected_url_part'] in self.driver.current_url
        elif scenario['case_type'] == "negative":
            error_message = self.login_page.get_error_message()
            assert scenario['expected_error'] in error_message