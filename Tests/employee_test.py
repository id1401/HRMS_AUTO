import time
import unittest
import pandas as pd
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.by import By
from selenium.common.exceptions import TimeoutException, StaleElementReferenceException
from Driver.driver_factory import DriverFactory
from Config.config_reader import ConfigReader
from Page.employee_page import EmployeePage
from Page.login_page import LoginPage
from Utils.excel_reader import ExcelReader


class TestEmployee(unittest.TestCase):
    def setUp(self):
        config = ConfigReader()
        self.driver = DriverFactory().create_driver()
        self.driver.get(config.get("base_url"))

        login_page = LoginPage(self.driver)
        login_page.login("BXZ252145961", "Duyen@@26/01/2003...")

        self.page = EmployeePage(self.driver)
        self.page.open_employee_module()
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable(
                (By.XPATH, '//*[@id="root"]/div[2]/div/div[3]/div/div/div/div[2]/div[1]/div/button[5]'))
        )
        self.page.click_create_button()

        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//button[.//p[text()='Contact & Address']]"))
        )
        self.page.switch_to_contract_address_tab()

        self.page.select_country()
        WebDriverWait(self.driver, 10).until(
            EC.element_to_be_clickable((By.XPATH, "//p[normalize-space()='INDONESIA']"))
        )
        self.page.click_country()

    def save_mismatch_to_excel(self, province, district, ui_wards, excel_wards, output_file):
        wards_only_in_ui = list(set(ui_wards) - set(excel_wards))
        wards_only_in_excel = list(set(excel_wards) - set(ui_wards))

        data = []
        for ward in wards_only_in_ui:
            data.append({
                'Province': province,
                'District': district,
                'Ward_UI': ward,
                'Ward_Excel': '',
                'Difference': 'Only in UI'
            })
        for ward in wards_only_in_excel:
            data.append({
                'Province': province,
                'District': district,
                'Ward_UI': '',
                'Ward_Excel': ward,
                'Difference': 'Only in Excel'
            })

        df = pd.DataFrame(data, columns=['Province', 'District', 'Ward_UI', 'Ward_Excel', 'Difference'])
        df.to_excel(output_file, index=False, sheet_name='Ward_Mismatch')

        print(f"❌ Danh sách xã không khớp cho tỉnh '{province}', huyện '{district}'")
        print(f"Đã lưu chi tiết vào file: {output_file}")
        if wards_only_in_ui:
            print(f"Các xã chỉ có trong UI ({len(wards_only_in_ui)}):")
            print("\n".join(wards_only_in_ui))
        if wards_only_in_excel:
            print(f"Các xã chỉ có trong Excel ({len(wards_only_in_excel)}):")
            print("\n".join(wards_only_in_excel))

    def test_verify_all_provinces_districts_wards(self):
        reader = ExcelReader()

        provinces_excel_df = reader.read_sheet("Sheet1")
        provinces_excel = [name.split('/')[0].strip().replace('\u00A0', ' ') for name in
                           provinces_excel_df['ProvinceName_in'].tolist()]
        print(f"Đã tải {len(provinces_excel)} tỉnh từ Excel:")
        print("\n".join(provinces_excel))

        ui_provinces = self.page.get_province_list()
        normalized_ui_provinces = [name.split('/')[0].strip().replace('\u00A0', ' ') for name in ui_provinces]
        print(f"\nĐã lấy {len(normalized_ui_provinces)} tỉnh từ giao diện:")
        print("\n".join(normalized_ui_provinces))

        self.assertEqual(
            set(normalized_ui_provinces),
            set(provinces_excel),
            f"Danh sách tỉnh trên giao diện không khớp với Excel\nUI: {normalized_ui_provinces}\nExcel: {provinces_excel}"
        )
        print("✅ Kiểm tra danh sách tỉnh: Khớp với dữ liệu Excel")

        districts_excel_df = reader.read_sheet("Sheet2")
        wards_excel_df = reader.read_sheet("Sheet3")

        for province in normalized_ui_provinces:
            print(f"\nKiểm tra huyện và xã cho tỉnh: {province}")
            try:
                self.page.select_province()
                time.sleep(1)  # 🛠️ Đảm bảo dropdown hiển thị ổn định trước khi click
                self.page.click_province(province)
                print(f"Đã chọn tỉnh: {province}")

                self.page.select_district()
                ui_districts = self.page.get_district_list()
                normalized_ui_districts = [name.strip().replace('\u00A0', ' ') for name in ui_districts]
                print(f"Đã lấy {len(normalized_ui_districts)} huyện từ giao diện cho {province}:")
                print("\n".join(normalized_ui_districts))

                filtered_provinces = provinces_excel_df[
                    provinces_excel_df['ProvinceName_in'].str.contains(province, case=False, na=False)
                ]
                if filtered_provinces.empty:
                    print(f"Không tìm thấy tỉnh '{province}' trong Excel")
                    continue

                province_code = filtered_provinces['RefGeo'].iloc[0]
                districts_excel = districts_excel_df[
                    districts_excel_df['Pro_Code'] == province_code
                ]['Regency/City_IN'].tolist()
                districts_excel = [name.strip().replace('\u00A0', ' ') for name in districts_excel]
                print(f"Đã tải {len(districts_excel)} huyện từ Excel cho {province}:")
                print("\n".join(districts_excel))

                self.assertEqual(
                    set(normalized_ui_districts),
                    set(districts_excel),
                    f"Danh sách huyện không khớp cho {province}\nUI: {normalized_ui_districts}\nExcel: {districts_excel}"
                )
                print(f"✅ Danh sách huyện khớp cho {province}")

                for district in normalized_ui_districts:
                    print(f"\nKiểm tra xã cho huyện: {district}")
                    try:
                        self.page.select_district()
                        self.page.click_regency(district)
                        print(f"Đã chọn huyện: {district}")

                        self.page.select_ward()
                        ui_wards = self.page.get_ward_list()
                        normalized_ui_wards = [name.strip().replace('\u00A0', ' ') for name in ui_wards]
                        print(f"Đã lấy {len(normalized_ui_wards)} xã từ giao diện cho {district}:")
                        print("\n".join(normalized_ui_wards))

                        filtered_districts = districts_excel_df[
                            districts_excel_df['Regency/City_IN'].str.contains(district, case=False, na=False)
                        ]
                        if filtered_districts.empty:
                            print(f"Không tìm thấy huyện '{district}' trong Excel")
                            continue

                        district_code = filtered_districts['Regency/City_Code'].iloc[0]
                        wards_excel = wards_excel_df[
                            wards_excel_df['Ref_KAB_code'] == district_code
                        ]['Kecamatan_Name'].tolist()
                        wards_excel = [name.strip().replace('\u00A0', ' ') for name in wards_excel]
                        print(f"Đã tải {len(wards_excel)} xã từ Excel cho {district}:")
                        print("\n".join(wards_excel))

                        if set(normalized_ui_wards) != set(wards_excel):
                            output_file = f"ward_mismatch_{district.replace(' ', '_')}.xlsx"
                            self.save_mismatch_to_excel(province, district, normalized_ui_wards, wards_excel, output_file)
                            self.fail(
                                f"Danh sách xã không khớp cho tỉnh '{province}', huyện '{district}'\nUI: {normalized_ui_wards}\nExcel: {wards_excel}"
                            )
                        print(f"✅ Danh sách xã khớp cho {district}")

                    except (TimeoutException, StaleElementReferenceException) as e:
                        print(f"Lỗi khi xử lý huyện '{district}' trong tỉnh '{province}': {str(e)}")
                        continue

            except (TimeoutException, StaleElementReferenceException) as e:
                print(f"Lỗi khi xử lý tỉnh '{province}': {str(e)}")
                continue

    def tearDown(self):
        self.driver.quit()


if __name__ == "__main__":
    unittest.main()
