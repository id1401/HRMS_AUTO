import time
import unittest
from Driver.driver_factory import DriverFactory
from Config.config_reader import ConfigReader
from Page.employee_page import EmployeePage
from Page.login_page import LoginPage
from Utils.excel_reader import ExcelReader
import pandas as pd

class TestSingleProvince(unittest.TestCase):
    def setUp(self):
        config = ConfigReader()
        self.driver = DriverFactory().create_driver()
        self.driver.get(config.get("base_url"))

        # Đăng nhập
        login_page = LoginPage(self.driver)
        login_page.login("BXZ252145961", "Duyen@@26/01/2003...")

        # Khởi tạo EmployeePage
        self.page = EmployeePage(self.driver)

    def test_check_province_district_ward_for_one_province(self):
        target_province = "Provinsi Aceh"
        reader = ExcelReader()

        # Đọc dữ liệu từ file Excel
        provinces_excel_df = reader.read_sheet("Sheet1")
        districts_excel_df = reader.read_sheet("Sheet2")
        wards_excel_df = reader.read_sheet("Sheet3")

        # Lấy danh sách huyện từ Excel cho tỉnh target_province
        filtered_provinces = provinces_excel_df[
            provinces_excel_df['ProvinceName_in'].str.contains(target_province, case=False, na=False)
        ]
        if filtered_provinces.empty:
            self.fail(f"Không tìm thấy tỉnh '{target_province}' trong Excel")

        province_code = filtered_provinces['RefGeo'].iloc[0]
        districts_excel = districts_excel_df[
            districts_excel_df['Pro_Code'] == province_code
        ]['Regency/City_IN'].tolist()
        districts_excel = [name.strip().replace('\u00A0', ' ') for name in districts_excel]
        print(f"Đã tải {len(districts_excel)} huyện từ Excel cho {target_province}:")
        print("\n".join(districts_excel))

        # Bắt đầu kiểm tra giao diện
        try:
            # Mở module Employee
            self.page.open_employee_module()

            # Nhấp nút Create
            self.page.click_create_button()

            # Chuyển sang tab Contact & Address
            self.page.switch_to_contract_address_tab()

            # Chọn quốc gia
            self.page.select_country()
            self.page.click_country()

            # Chọn tỉnh
            self.page.select_province()
            self.page.click_province_first()
            time.sleep(1)

            # Lấy danh sách huyện từ giao diện
            self.page.select_district()
            district_list = self.page.get_district_list()
            print(f"Danh sách huyện của tỉnh {target_province} từ giao diện:")
            for d in district_list:
                print(f" - {d}")

            # So sánh danh sách huyện
            self.assertEqual(
                set(district_list),
                set(districts_excel),
                f"Danh sách huyện không khớp cho {target_province}\nUI: {district_list}\nExcel: {districts_excel}"
            )
            print(f"✅ Danh sách huyện khớp cho {target_province}")


            # Kiểm tra xã cho huyện đầu tiên (nếu có)
            if district_list:
                first_district = district_list[0]
                print(f"\nKiểm tra xã cho huyện: {first_district}")

                # Chọn huyện
                self.page.select_district()
                self.page.click_regency(first_district)
                time.sleep(1)

                # Lấy danh sách xã từ giao diện
                self.page.select_ward()
                ward_list = self.page.get_ward_list()
                print(f"Danh sách xã của huyện {first_district} từ giao diện:")
                for w in ward_list:
                    print(f"   * {w}")

                # Lấy danh sách xã từ Excel
                filtered_districts = districts_excel_df[
                    districts_excel_df['Regency/City_IN'].str.contains(first_district, case=False, na=False)
                ]
                if filtered_districts.empty:
                    self.fail(f"Không tìm thấy huyện '{first_district}' trong Excel")

                district_code = filtered_districts['Regency/City_Code'].iloc[0]
                wards_excel = wards_excel_df[
                    wards_excel_df['Ref_KAB_code'] == district_code
                ]['Kecamatan_Name'].tolist()
                wards_excel = [name.strip().replace('\u00A0', ' ') for name in wards_excel]
                print(f"Đã tải {len(wards_excel)} xã từ Excel cho {first_district}:")
                print("\n".join(wards_excel))

                # So sánh danh sách xã
                self.assertEqual(
                    set(ward_list),
                    set(wards_excel),
                    f"Danh sách xã không khớp cho huyện '{first_district}'\nUI: {ward_list}\nExcel: {wards_excel}"
                )
                print(f"✅ Danh sách xã khớp cho {first_district}")

            else:
                print("⚠️ Không có huyện nào hiển thị!")

        except Exception as e:
            self.driver.save_screenshot(f"error_test_{target_province.replace(' ', '_')}.png")
            self.fail(f"Lỗi trong quá trình kiểm tra tỉnh '{target_province}': {str(e)}")

    def tearDown(self):
        self.driver.quit()

if __name__ == "__main__":
    unittest.main()