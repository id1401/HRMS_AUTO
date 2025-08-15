import time
from selenium.common import TimeoutException, StaleElementReferenceException
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.webdriver.support.wait import WebDriverWait

class EmployeePage:
    def __init__(self, driver):
        self.driver = driver

    def open_employee_module(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//p[contains(text(), 'Employee')]/ancestor::div[contains(@class, 'MuiBox-root')]"))).click()

    def click_create_button(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '//*[@id="root"]/div[2]/div/div[3]/div/div/div/div[2]/div[1]/div/button[5]'))).click()

    def switch_to_contract_address_tab(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//p[text()='Contact & Address']]"))).click()

    def select_country(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[3]/div[3]/div/div/div[1]/div/div[2]/div[2]/div/div[3]/div/div/div[1]/div'))).click()

    def click_country(self, country_name="INDONESIA"):
        try:
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )
            country_option = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, f"//p[normalize-space()='{country_name}']"))
            )
            self.driver.execute_script("arguments[0].scrollIntoView(true);", country_option)
            time.sleep(0.5)
            country_option.click()
        except TimeoutException as e:
            print(f"Error: Cannot click country '{country_name}': {str(e)}")
            raise

    def select_province(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[3]/div[3]/div/div/div[1]/div/div[2]/div[2]/div/div[3]/div/div/div[2]/div'))).click()

    def get_province_list(self):
        try:
            self.select_province()
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )
            province_elements = self.driver.find_elements(By.XPATH, "//ul[@role='listbox']//p")
            return [elem.text.strip() for elem in province_elements if elem.text.strip()]
        except TimeoutException as e:
            print(f"Error: Cannot get province list: {str(e)}")
            raise

    def click_province(self, province_name):
        try:
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )

            retries = 3
            for attempt in range(retries):
                try:
                    if province_name.strip().lower() == "provinsi aceh":
                        print("⚠️ Xử lý đặc biệt cho tỉnh đầu tiên: Provinsi Aceh")
                        province_option = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable(
                                (By.XPATH, "//ul[@role='listbox']//p[contains(text(), 'Provinsi Aceh')]")
                            )
                        )
                    else:
                        province_option = WebDriverWait(self.driver, 10).until(
                            EC.element_to_be_clickable(
                                (By.XPATH, f"//ul[@role='listbox']//p[contains(text(), '{province_name}')]")
                            )
                        )

                    self.driver.execute_script("arguments[0].scrollIntoView(true);", province_option)
                    time.sleep(0.5)
                    province_option.click()
                    print(f"✅ Clicked province '{province_name}'")
                    return

                except (TimeoutException, StaleElementReferenceException) as e:
                    print(f"⏳ Attempt {attempt + 1} failed for '{province_name}': {str(e)}")
                    if attempt == retries - 1:
                        raise TimeoutException(f"❌ Failed to click '{province_name}' after retries")
                    time.sleep(1)

        except TimeoutException as e:
            print(f"❌ Autocomplete list not found or province '{province_name}' not clickable: {str(e)}")
            raise

    def select_district(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[3]/div[3]/div/div/div[1]/div/div[2]/div[2]/div/div[3]/div/div/div[3]/div'))).click()

    def get_district_list(self):
        try:
            WebDriverWait(self.driver, 15).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )
            retries = 3
            for attempt in range(retries):
                try:
                    district_elements = WebDriverWait(self.driver, 15).until(
                        EC.visibility_of_all_elements_located((By.XPATH, "//ul[@role='listbox']//p"))
                    )
                    for element in district_elements:
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                        time.sleep(0.2)
                    districts = [element.text.split('/')[0].strip().replace('\u00A0', ' ') for element in district_elements]
                    return districts
                except (TimeoutException, StaleElementReferenceException) as e:
                    print(f"Attempt {attempt + 1} failed to get district list: {str(e)}")
                    if attempt == retries - 1:
                        raise TimeoutException("Failed to get district list after retries")
                    time.sleep(1)
        except TimeoutException as e:
            print(f"Error: Autocomplete list not found: {str(e)}")
            raise

    def click_regency(self, regency_name):
        try:
            WebDriverWait(self.driver, 15).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )
            retries = 3
            for attempt in range(retries):
                try:
                    regency_option = WebDriverWait(self.driver, 15).until(
                        EC.element_to_be_clickable(
                            (By.XPATH, f"//ul[@role='listbox']//p[contains(text(), '{regency_name}')]"))
                    )
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", regency_option)
                    time.sleep(0.5)
                    regency_option.click()
                    print(f"Clicked '{regency_name}'")
                    return
                except (TimeoutException, StaleElementReferenceException) as e:
                    print(f"Attempt {attempt + 1} failed to click '{regency_name}': {str(e)}")
                    if attempt == retries - 1:
                        raise TimeoutException(f"Failed to click '{regency_name}' after retries")
                    time.sleep(1)
        except TimeoutException as e:
            print(f"Error: Autocomplete list not found or regency '{regency_name}' not clickable: {str(e)}")
            raise

    def select_ward(self):
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, '/html/body/div[3]/div[3]/div/div/div[1]/div/div[2]/div[2]/div/div[3]/div/div/div[4]/div'))).click()

    def get_ward_list(self):
        try:
            WebDriverWait(self.driver, 15).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )
            retries = 3
            for attempt in range(retries):
                try:
                    ward_elements = WebDriverWait(self.driver, 15).until(
                        EC.visibility_of_all_elements_located((By.XPATH, "//ul[@role='listbox']//p"))
                    )
                    for element in ward_elements:
                        self.driver.execute_script("arguments[0].scrollIntoView(true);", element)
                        time.sleep(0.2)
                    wards = [element.text.split('/')[0].strip().replace('\u00A0', ' ') for element in ward_elements]
                    return wards
                except (TimeoutException, StaleElementReferenceException) as e:
                    print(f"Attempt {attempt + 1} failed to get ward list: {str(e)}")
                    if attempt == retries - 1:
                        raise TimeoutException("Failed to get ward list after retries")
                    time.sleep(1)
        except TimeoutException as e:
            print(f"Error: Autocomplete list not found: {str(e)}")
            raise

    def click_province_first(self):
        try:
            # Wait for the autocomplete list to be visible
            WebDriverWait(self.driver, 10).until(
                EC.visibility_of_element_located((By.CSS_SELECTOR, "ul.MuiAutocomplete-listbox"))
            )

            retries = 3
            for attempt in range(retries):
                try:

                    first_province_option = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable(
                            (By.XPATH, "//ul[@role='listbox']//p[contains(text(), 'Provinsi Aceh')]"))
                    )

                    # Scroll to the element to ensure it's in view
                    self.driver.execute_script("arguments[0].scrollIntoView(true);", first_province_option)
                    time.sleep(0.5)  # Small delay to ensure scroll completes

                    # Attempt to click
                    first_province_option.click()
                    return  # Exit if click is successful

                except (TimeoutException, StaleElementReferenceException) as e:
                    print(f"Attempt {attempt + 1} failed: {str(e)}")
                    if attempt == retries - 1:
                        raise TimeoutException("Failed to click 'Provinsi Aceh' after retries")
                    time.sleep(1)  # Wait before retrying

        except TimeoutException as e:
            print(f"Error: Autocomplete list not found or province not clickable: {str(e)}")
            raise
