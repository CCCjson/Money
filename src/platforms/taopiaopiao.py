"""
淘票票抢票模块
"""

import time
from typing import Dict, List
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

from .base_grabber import BaseGrabber


class TaopiaoPiaoGrabber(BaseGrabber):
    """淘票票抢票器"""

    def __init__(self, config: Dict, account: Dict):
        super().__init__(config, account)
        self.login_url = "https://www.taopiaopiao.com"
        self.base_url = "https://www.taopiaopiao.com"

    def login(self) -> bool:
        """登录淘票票账号"""
        try:
            self.logger.info("访问淘票票页面...")
            self.driver.get(self.login_url)
            time.sleep(2)

            # 尝试加载已保存的cookies
            cookie_file = f"taopiaopiao_{self.account['username']}.pkl"
            if self.load_cookies(cookie_file):
                self.driver.get(self.base_url)
                time.sleep(2)

                # 检查是否已登录
                if self._check_login_status():
                    self.logger.info("使用cookies登录成功")
                    return True

            # 淘票票需要淘宝/支付宝登录
            self.logger.info("请在浏览器中完成登录...")
            self.notifier.info("请使用淘宝或支付宝账号登录")

            # 点击登录按钮
            try:
                login_btn = self.driver.find_element(By.CLASS_NAME, "login-btn")
                login_btn.click()
                time.sleep(2)
            except:
                pass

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
            # 检查是否有用户头像或昵称
            self.driver.find_element(By.CLASS_NAME, "user-avatar")
            return True  # 已登录
        except NoSuchElementException:
            return False  # 还未登录

    def search_tickets(self, movie_url: str = None, city: str = "北京", **kwargs) -> List[Dict]:
        """
        搜索电影票

        Args:
            movie_url: 电影详情页URL
            city: 城市
            **kwargs: 其他搜索参数

        Returns:
            可用影院和场次列表
        """
        try:
            if movie_url:
                self.logger.info(f"访问电影页面: {movie_url}")
                self.driver.get(movie_url)
                time.sleep(3)
            else:
                self.logger.error("请提供电影详情页URL")
                return []

            # 解析票务信息
            tickets = self._parse_ticket_info()

            return tickets

        except Exception as e:
            self.logger.error(f"搜索票务失败: {e}", exc_info=True)
            return []

    def _parse_ticket_info(self) -> List[Dict]:
        """解析电影票信息"""
        tickets = []

        try:
            # 等待页面加载
            time.sleep(2)

            # 检查是否有购票按钮
            try:
                buy_buttons = self.driver.find_elements(By.CLASS_NAME, "buy-btn")
                for btn in buy_buttons:
                    if btn.is_displayed() and btn.is_enabled():
                        ticket_info = {
                            'available': True,
                            'status': '可购买'
                        }
                        tickets.append(ticket_info)
                        self.logger.info("发现可购买电影票")
                        break
            except:
                self.logger.info("暂无可购买电影票")

        except Exception as e:
            self.logger.error(f"解析票务信息失败: {e}")

        return tickets

    def book_ticket(self, ticket_info: Dict) -> bool:
        """
        预订电影票

        Args:
            ticket_info: 票务信息

        Returns:
            预订是否成功
        """
        try:
            self.logger.info("开始购票...")

            # 点击购票按钮
            buy_button = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.CLASS_NAME, "buy-btn"))
            )
            buy_button.click()
            self.logger.info("已点击购票按钮")
            time.sleep(2)

            # 选择影院和场次
            self.logger.info("请在浏览器中选择影院、场次和座位")
            self.notifier.info("请在浏览器中选择影院、场次和座位")
            input("选择完成后按回车继续...")

            return True

        except Exception as e:
            self.logger.error(f"购票失败: {e}", exc_info=True)
            return False

    def pay(self) -> bool:
        """支付订单"""
        try:
            self.logger.info("等待支付...")

            # 淘票票的支付需要手动完成
            self.notifier.warning("请在浏览器中完成支付")
            input("完成支付后按回车...")

            return True

        except Exception as e:
            self.logger.error(f"支付失败: {e}", exc_info=True)
            return False
