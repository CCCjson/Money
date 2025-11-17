"""
12306火车票抢票模块
"""

import time
from typing import Dict, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_grabber import BaseGrabber


class Railway12306Grabber(BaseGrabber):
    """12306火车票抢票器"""

    def __init__(self, config: Dict, account: Dict):
        super().__init__(config, account)
        self.login_url = "https://kyfw.12306.cn/otn/resources/login.html"
        self.index_url = "https://kyfw.12306.cn/otn/leftTicket/init"
        self.base_url = "https://kyfw.12306.cn"

    def login(self) -> bool:
        """登录12306账号"""
        try:
            self.logger.info("访问12306登录页面...")
            self.driver.get(self.login_url)
            time.sleep(2)

            # 尝试加载已保存的cookies
            cookie_file = f"12306_{self.account['username']}.pkl"
            if self.load_cookies(cookie_file):
                self.driver.get(self.index_url)
                time.sleep(2)

                # 检查是否已登录
                if self._check_login_status():
                    self.logger.info("使用cookies登录成功")
                    return True

            # 需要重新登录
            self.logger.info("开始账号密码登录...")

            # 切换到账号密码登录
            try:
                account_login_tab = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.ID, "J-userName"))
                )
                account_login_tab.click()
                time.sleep(1)
            except:
                self.logger.warning("未找到账号登录选项，尝试继续...")

            # 输入用户名
            username_input = self.driver.find_element(By.ID, "J-userName")
            username_input.clear()
            username_input.send_keys(self.account['username'])

            # 输入密码
            password_input = self.driver.find_element(By.ID, "J-password")
            password_input.clear()
            password_input.send_keys(self.account['password'])

            # 处理验证码
            self._handle_captcha()

            # 点击登录按钮
            login_button = self.driver.find_element(By.ID, "J-login")
            login_button.click()

            # 等待登录成功
            time.sleep(3)

            # 检查登录状态
            if self._check_login_status():
                self.logger.info("登录成功")
                # 保存cookies
                self.save_cookies(cookie_file)
                return True
            else:
                self.logger.error("登录失败")
                return False

        except Exception as e:
            self.logger.error(f"登录过程出错: {e}", exc_info=True)
            return False

    def _check_login_status(self) -> bool:
        """检查登录状态"""
        try:
            # 检查是否有用户名显示或个人中心链接
            self.driver.find_element(By.ID, "J-userName")
            return False  # 还在登录页面
        except NoSuchElementException:
            return True  # 已登录

    def _handle_captcha(self):
        """处理验证码"""
        try:
            # 等待验证码加载
            time.sleep(2)

            # 检查是否有验证码
            captcha_img = self.driver.find_element(By.ID, "J-loginImg")
            if captcha_img.is_displayed():
                self.logger.info("检测到验证码，需要手动点选...")
                self.notifier.warning("请在浏览器中完成验证码点选")

                # 等待用户手动完成验证码
                input("请完成验证码后按回车继续...")

        except NoSuchElementException:
            self.logger.info("未检测到验证码")

    def search_tickets(self, from_station: str, to_station: str,
                      train_date: str, train_type: str = None) -> List[Dict]:
        """
        搜索火车票

        Args:
            from_station: 出发站
            to_station: 到达站
            train_date: 乘车日期 (格式: YYYY-MM-DD)
            train_type: 车次类型 (可选: 'G', 'D', 'C', 'K', 'T', 'Z')

        Returns:
            可用车次列表
        """
        try:
            self.logger.info(f"搜索车票: {from_station} -> {to_station}, {train_date}")

            # 访问查询页面
            self.driver.get(self.index_url)
            time.sleep(2)

            # 输入出发站
            from_station_input = self.driver.find_element(By.ID, "fromStationText")
            from_station_input.clear()
            from_station_input.send_keys(from_station)
            time.sleep(1)
            # 选择第一个匹配项
            first_option = self.driver.find_element(By.CSS_SELECTOR, "#panel_cities li")
            first_option.click()

            # 输入到达站
            to_station_input = self.driver.find_element(By.ID, "toStationText")
            to_station_input.clear()
            to_station_input.send_keys(to_station)
            time.sleep(1)
            # 选择第一个匹配项
            first_option = self.driver.find_element(By.CSS_SELECTOR, "#panel_cities li")
            first_option.click()

            # 输入日期
            date_input = self.driver.find_element(By.ID, "train_date")
            # 使用JavaScript设置日期值
            self.driver.execute_script(f"arguments[0].value = '{train_date}';", date_input)

            # 点击查询按钮
            search_button = self.driver.find_element(By.ID, "query_ticket")
            search_button.click()

            # 等待查询结果加载
            time.sleep(3)

            # 解析查询结果
            tickets = self._parse_ticket_results(train_type)

            return tickets

        except Exception as e:
            self.logger.error(f"搜索车票失败: {e}", exc_info=True)
            return []

    def _parse_ticket_results(self, train_type: str = None) -> List[Dict]:
        """解析车票查询结果"""
        tickets = []

        try:
            # 等待结果表格加载
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "queryLeftTable"))
            )

            # 获取所有车次行
            train_rows = self.driver.find_elements(By.CSS_SELECTOR, "#queryLeftTable tbody tr[datatran]")

            for row in train_rows:
                try:
                    # 提取车次信息
                    train_code = row.find_element(By.CSS_SELECTOR, "td.number div a").text.strip()

                    # 如果指定了车次类型，进行过滤
                    if train_type and not train_code.startswith(train_type):
                        continue

                    # 提取其他信息
                    ticket_info = {
                        'train_code': train_code,
                        'from_station': row.find_element(By.CSS_SELECTOR, "td.cds strong").text.strip(),
                        'to_station': row.find_element(By.CSS_SELECTOR, "td.cdd strong").text.strip(),
                        'start_time': row.find_element(By.CSS_SELECTOR, "td.cds strong + div").text.strip(),
                        'arrive_time': row.find_element(By.CSS_SELECTOR, "td.cdd strong + div").text.strip(),
                        'duration': row.find_element(By.CSS_SELECTOR, "td.ls strong").text.strip(),
                    }

                    # 获取座位余票信息
                    seat_columns = row.find_elements(By.CSS_SELECTOR, "td")
                    if len(seat_columns) > 10:
                        ticket_info['seats'] = {
                            'business_seat': seat_columns[3].text.strip() if len(seat_columns) > 3 else '--',
                            'first_class': seat_columns[4].text.strip() if len(seat_columns) > 4 else '--',
                            'second_class': seat_columns[5].text.strip() if len(seat_columns) > 5 else '--',
                            'hard_sleeper': seat_columns[6].text.strip() if len(seat_columns) > 6 else '--',
                            'soft_sleeper': seat_columns[7].text.strip() if len(seat_columns) > 7 else '--',
                            'hard_seat': seat_columns[8].text.strip() if len(seat_columns) > 8 else '--',
                        }

                    # 检查是否有余票
                    has_tickets = any(
                        seat != '--' and seat != '无' and seat != ''
                        for seat in ticket_info.get('seats', {}).values()
                    )

                    if has_tickets:
                        tickets.append(ticket_info)
                        self.logger.info(f"找到车次: {ticket_info['train_code']} - {ticket_info['start_time']}")

                except Exception as e:
                    self.logger.debug(f"解析车次信息出错: {e}")
                    continue

        except Exception as e:
            self.logger.error(f"解析查询结果失败: {e}")

        return tickets

    def book_ticket(self, ticket_info: Dict) -> bool:
        """
        预订车票

        Args:
            ticket_info: 车票信息

        Returns:
            预订是否成功
        """
        try:
            self.logger.info(f"开始预订车票: {ticket_info['train_code']}")

            # 点击预订按钮
            # 这里需要根据实际的页面元素来定位预订按钮
            # 由于12306的页面结构可能变化，这里提供一个基本框架

            # 等待用户手动完成后续操作
            self.notifier.info(f"请在浏览器中完成车票预订: {ticket_info['train_code']}")
            input("请完成选座和乘客选择后按回车继续...")

            return True

        except Exception as e:
            self.logger.error(f"预订车票失败: {e}", exc_info=True)
            return False

    def pay(self) -> bool:
        """支付订单"""
        try:
            self.logger.info("开始支付订单...")

            # 12306的支付流程需要手动完成
            self.notifier.warning("请在浏览器中完成支付")
            input("完成支付后按回车...")

            return True

        except Exception as e:
            self.logger.error(f"支付失败: {e}", exc_info=True)
            return False
