"""
大麦网抢票模块
"""

import time
from typing import Dict, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_grabber import BaseGrabber


class DamaiGrabber(BaseGrabber):
    """大麦网抢票器"""

    def __init__(self, config: Dict, account: Dict):
        super().__init__(config, account)
        self.login_url = "https://passport.damai.cn/login"
        self.base_url = "https://www.damai.cn"

    def login(self) -> bool:
        """登录大麦网账号"""
        try:
            self.logger.info("访问大麦网登录页面...")
            self.driver.get(self.login_url)
            time.sleep(2)

            # 尝试加载已保存的cookies
            cookie_file = f"damai_{self.account['username']}.pkl"
            if self.load_cookies(cookie_file):
                self.driver.get(self.base_url)
                time.sleep(2)

                # 检查是否已登录
                if self._check_login_status():
                    self.logger.info("使用cookies登录成功")
                    return True

            # 需要重新登录
            self.logger.info("请在浏览器中完成登录...")
            self.notifier.info("请在浏览器中扫码或输入账号密码登录")

            # 等待用户手动登录
            input("登录完成后按回车继续...")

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
            # 检查是否有登录按钮
            self.driver.find_element(By.CLASS_NAME, "login-label")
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

            # 检查是否有可购买按钮
            try:
                buy_button = self.driver.find_element(By.CLASS_NAME, "buybtn")
                if buy_button.is_displayed() and buy_button.is_enabled():
                    ticket_info = {
                        'available': True,
                        'status': '可购买'
                    }
                    tickets.append(ticket_info)
                    self.logger.info("发现可购买票务")
            except NoSuchElementException:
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
                EC.element_to_be_clickable((By.CLASS_NAME, "buybtn"))
            )

            # 点击购买按钮
            buy_button.click()
            self.logger.info("已点击购买按钮")
            time.sleep(2)

            # 选择场次（如果需要）
            try:
                # 选择第一个可用场次
                perform_item = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "perform__order__select"))
                )
                perform_item.click()
                time.sleep(1)

                # 选择第一个可用选项
                first_option = self.driver.find_element(By.CSS_SELECTOR, ".perform__order__select__option")
                first_option.click()
                time.sleep(1)
            except:
                self.logger.info("无需选择场次或场次已选定")

            # 选择票档（如果需要）
            try:
                # 选择第一个可用票档
                price_item = WebDriverWait(self.driver, 5).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "price__item"))
                )
                price_item.click()
                self.logger.info("已选择票档")
                time.sleep(1)
            except:
                self.logger.info("无需选择票档或票档已选定")

            # 选择购买数量（默认1张）
            try:
                buy_num_btn = self.driver.find_element(By.CLASS_NAME, "buybtn")
                buy_num_btn.click()
                time.sleep(2)
            except:
                pass

            # 确认购买
            try:
                confirm_btn = WebDriverWait(self.driver, 10).until(
                    EC.element_to_be_clickable((By.CLASS_NAME, "submit-wrapper"))
                )
                confirm_btn.click()
                self.logger.info("已提交订单")
                time.sleep(3)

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

            # 大麦网的支付需要手动完成
            self.notifier.warning("请在浏览器中完成支付")
            input("完成支付后按回车...")

            return True

        except Exception as e:
            self.logger.error(f"支付失败: {e}", exc_info=True)
            return False
