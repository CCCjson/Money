"""
摩天轮票务抢票模块
"""

import time
from typing import Dict, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_grabber import BaseGrabber


class MotianlunGrabber(BaseGrabber):
    """摩天轮抢票器"""

    def __init__(self, config: Dict, account: Dict):
        super().__init__(config, account)
        self.login_url = "https://www.tking.cn/login"
        self.base_url = "https://www.tking.cn"

    def login(self) -> bool:
        """登录摩天轮账号"""
        try:
            self.logger.info("访问摩天轮登录页面...")
            self.driver.get(self.login_url)
            time.sleep(2)

            # 尝试加载已保存的cookies
            cookie_file = f"motianlun_{self.account['username']}.pkl"
            if self.load_cookies(cookie_file):
                self.driver.get(self.base_url)
                time.sleep(2)

                # 检查是否已登录
                if self._check_login_status():
                    self.logger.info("使用cookies登录成功")
                    return True

            # 需要重新登录
            self.logger.info("开始账号密码登录...")

            try:
                # 切换到密码登录
                pwd_tab = self.driver.find_element(By.CLASS_NAME, "pwd-login-tab")
                pwd_tab.click()
                time.sleep(1)
            except:
                self.logger.info("已在密码登录模式")

            # 输入手机号
            phone_input = self.driver.find_element(By.NAME, "phone")
            phone_input.clear()
            phone_input.send_keys(self.account['username'])

            # 输入密码
            password_input = self.driver.find_element(By.NAME, "password")
            password_input.clear()
            password_input.send_keys(self.account['password'])

            # 点击登录按钮
            login_button = self.driver.find_element(By.CLASS_NAME, "login-btn")
            login_button.click()

            # 等待登录完成
            time.sleep(3)

            # 检查登录状态
            if self._check_login_status():
                self.logger.info("登录成功")
                # 保存cookies
                self.save_cookies(cookie_file)
                return True
            else:
                # 可能需要验证码或其他验证
                self.logger.warning("登录可能需要额外验证，请手动完成")
                self.notifier.warning("请在浏览器中完成登录验证")
                input("完成验证后按回车继续...")

                if self._check_login_status():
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
            # 检查是否有登录入口
            self.driver.find_element(By.CLASS_NAME, "login-entry")
            return False  # 还未登录
        except NoSuchElementException:
            return True  # 已登录

    def search_tickets(self, event_url: str = None, **kwargs) -> List[Dict]:
        """
        搜索演出票务

        Args:
            event_url: 演出活动的URL
            **kwargs: 其他搜索参数

        Returns:
            可用票务列表
        """
        try:
            if event_url:
                self.logger.info(f"访问演出页面: {event_url}")
                self.driver.get(event_url)
                time.sleep(3)
            else:
                self.logger.error("请提供演出活动URL")
                return []

            # 解析票务信息
            tickets = self._parse_ticket_info()

            return tickets

        except Exception as e:
            self.logger.error(f"搜索票务失败: {e}", exc_info=True)
            return []

    def _parse_ticket_info(self) -> List[Dict]:
        """解析票务信息"""
        tickets = []

        try:
            # 等待页面加载
            time.sleep(2)

            # 检查是否有立即购票按钮
            try:
                buy_buttons = self.driver.find_elements(By.CLASS_NAME, "buy-btn")
                for btn in buy_buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        ticket_info = {
                            'available': True,
                            'status': '可购买'
                        }
                        tickets.append(ticket_info)
                        self.logger.info("发现可购买票务")
                        break
            except:
                self.logger.info("暂无可购买票务")

        except Exception as e:
            self.logger.error(f"解析票务信息失败: {e}")

        return tickets

    def book_ticket(self, ticket_info: Dict) -> bool:
        """
        预订票务

        Args:
            ticket_info: 票务信息

        Returns:
            预订是否成功
        """
        try:
            self.logger.info("开始抢票...")

            # 等待购买按钮可点击
            buy_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "buy-btn"))
            )

            # 点击购买按钮
            buy_button.click()
            self.logger.info("已点击购买按钮")
            time.sleep(2)

            # 选择场次和票价
            try:
                # 选择第一个可用场次
                session_items = self.driver.find_elements(By.CLASS_NAME, "session-item")
                if session_items:
                    session_items[0].click()
                    time.sleep(1)

                # 选择第一个可用票价
                price_items = self.driver.find_elements(By.CLASS_NAME, "price-item")
                if price_items:
                    price_items[0].click()
                    time.sleep(1)
            except:
                self.logger.info("无需选择场次票价或已自动选定")

            # 选择数量（默认1张）
            # 点击确认购买
            try:
                confirm_btn = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "confirm-btn"))
                )
                confirm_btn.click()
                self.logger.info("已提交订单")
                time.sleep(2)

                return True

            except TimeoutException:
                self.logger.warning("未找到确认按钮，可能需要手动操作")
                self.notifier.warning("请在浏览器中完成后续操作")
                input("完成后按回车继续...")
                return True

        except Exception as e:
            self.logger.error(f"预订票务失败: {e}", exc_info=True)
            return False

    def pay(self) -> bool:
        """支付订单"""
        try:
            self.logger.info("等待支付...")

            # 摩天轮的支付需要手动完成
            self.notifier.warning("请在浏览器中完成支付")
            input("完成支付后按回车...")

            return True

        except Exception as e:
            self.logger.error(f"支付失败: {e}", exc_info=True)
            return False
