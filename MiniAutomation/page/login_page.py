from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC

class LoginPageObject:
    def __init__(self, driver):
        self.driver = driver
        # Định nghĩa các phần tử
        self.username_input = (By.ID, "username")
        self.password_input = (By.ID, "password")
        self.login_button = (By.CSS_SELECTOR, "button[type='submit']")
        self.error_message = (By.ID, "flash")

    def enter_username(self, username):
        wait = WebDriverWait(self.driver, 10)
        wait.until(EC.visibility_of_element_located(self.username_input))
        self.driver.find_element(*self.username_input).send_keys(username)

    def enter_password(self, password):
        wait = WebDriverWait(self.driver, 100)
        wait.until(EC.visibility_of_element_located(self.password_input))
        self.driver.find_element(*self.password_input).send_keys(password)

    def click_login(self):
        wait = WebDriverWait(self.driver, 100)
        wait.until(EC.element_to_be_clickable(self.login_button))
        self.driver.find_element(*self.login_button).click()

    def get_error_message(self):
        wait = WebDriverWait(self.driver, 100)
        wait.until(EC.visibility_of_element_located(self.error_message))
        return self.driver.find_element(*self.error_message).text