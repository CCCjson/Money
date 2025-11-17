"""
基础抢票类
所有平台的抢票类都继承自此基类
"""

from abc import ABC, abstractmethod
from typing import Dict, List, Optional
import time
import pickle
from pathlib import Path
from selenium import webdriver
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.service import Service as FirefoxService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from webdriver_manager.chrome import ChromeDriverManager
from webdriver_manager.firefox import GeckoDriverManager
from fake_useragent import UserAgent

from ..utils.logger import get_logger
from ..utils.notifier import Notifier
from ..utils.captcha import CaptchaRecognizer


class BaseGrabber(ABC):
    """抢票基类"""

    def __init__(self, config: Dict, account: Dict):
        """
        初始化抢票器

        Args:
            config: 系统配置
            account: 账号信息
        """
        self.config = config
        self.account = account
        self.logger = get_logger(f"{self.__class__.__name__}")
        self.notifier = Notifier(
            enable_desktop=config.get('notification', {}).get('desktop', True),
            enable_sound=config.get('notification', {}).get('sound', True)
        )
        self.captcha_recognizer = CaptchaRecognizer(
            auto_recognize=config.get('captcha', {}).get('auto_recognize', True),
            save_path=config.get('captcha', {}).get('save_path', 'screenshots')
        )

        self.driver = None
        self.session_path = Path("sessions")
        self.session_path.mkdir(exist_ok=True)

    def init_driver(self):
        """初始化浏览器驱动"""
        browser_type = self.config.get('browser', {}).get('type', 'chrome').lower()
        headless = self.config.get('browser', {}).get('headless', False)
        driver_path = self.config.get('browser', {}).get('driver_path', '')

        self.logger.info(f"初始化浏览器驱动: {browser_type}")

        try:
            if browser_type == 'chrome':
                options = ChromeOptions()
                if headless:
                    options.add_argument('--headless')
                options.add_argument('--no-sandbox')
                options.add_argument('--disable-dev-shm-usage')
                options.add_argument('--disable-blink-features=AutomationControlled')
                options.add_experimental_option('excludeSwitches', ['enable-automation'])
                options.add_experimental_option('useAutomationExtension', False)

                # 设置User-Agent
                ua = UserAgent()
                options.add_argument(f'user-agent={ua.random}')

                if driver_path:
                    service = ChromeService(executable_path=driver_path)
                else:
                    service = ChromeService(ChromeDriverManager().install())

                self.driver = webdriver.Chrome(service=service, options=options)

            elif browser_type == 'firefox':
                options = FirefoxOptions()
                if headless:
                    options.add_argument('--headless')

                if driver_path:
                    service = FirefoxService(executable_path=driver_path)
                else:
                    service = FirefoxService(GeckoDriverManager().install())

                self.driver = webdriver.Firefox(service=service, options=options)

            else:
                raise ValueError(f"不支持的浏览器类型: {browser_type}")

            # 设置超时时间
            timeout = self.config.get('retry', {}).get('timeout', 10)
            self.driver.implicitly_wait(timeout)

            self.logger.info("浏览器驱动初始化成功")

        except Exception as e:
            self.logger.error(f"初始化浏览器驱动失败: {e}")
            raise

    def close_driver(self):
        """关闭浏览器驱动"""
        if self.driver:
            try:
                self.driver.quit()
                self.logger.info("浏览器驱动已关闭")
            except Exception as e:
                self.logger.error(f"关闭浏览器驱动失败: {e}")

    def save_cookies(self, filename: str):
        """保存cookies"""
        try:
            cookies = self.driver.get_cookies()
            cookie_file = self.session_path / filename
            with open(cookie_file, 'wb') as f:
                pickle.dump(cookies, f)
            self.logger.info(f"Cookies已保存: {cookie_file}")
        except Exception as e:
            self.logger.error(f"保存cookies失败: {e}")

    def load_cookies(self, filename: str) -> bool:
        """加载cookies"""
        try:
            cookie_file = self.session_path / filename
            if not cookie_file.exists():
                self.logger.warning(f"Cookies文件不存在: {cookie_file}")
                return False

            with open(cookie_file, 'rb') as f:
                cookies = pickle.load(f)

            for cookie in cookies:
                self.driver.add_cookie(cookie)

            self.logger.info(f"Cookies已加载: {cookie_file}")
            return True
        except Exception as e:
            self.logger.error(f"加载cookies失败: {e}")
            return False

    def retry_on_failure(self, func, *args, **kwargs):
        """失败重试装饰器"""
        max_attempts = self.config.get('retry', {}).get('max_attempts', 100)
        interval = self.config.get('retry', {}).get('interval', 0.5)

        for attempt in range(1, max_attempts + 1):
            try:
                return func(*args, **kwargs)
            except Exception as e:
                self.logger.warning(f"第 {attempt} 次尝试失败: {e}")
                if attempt < max_attempts:
                    time.sleep(interval)
                else:
                    self.logger.error(f"达到最大重试次数 {max_attempts}，放弃")
                    raise

    @abstractmethod
    def login(self) -> bool:
        """
        登录账号

        Returns:
            登录是否成功
        """
        pass

    @abstractmethod
    def search_tickets(self, **kwargs) -> List[Dict]:
        """
        搜索票务信息

        Returns:
            票务信息列表
        """
        pass

    @abstractmethod
    def book_ticket(self, ticket_info: Dict) -> bool:
        """
        预订票务

        Args:
            ticket_info: 票务信息

        Returns:
            预订是否成功
        """
        pass

    @abstractmethod
    def pay(self) -> bool:
        """
        支付订单

        Returns:
            支付是否成功
        """
        pass

    def monitor_tickets(self, interval: int = 5, **search_params):
        """
        监控票务（有票时通知）

        Args:
            interval: 检查间隔（秒）
            **search_params: 搜索参数
        """
        self.logger.info("开始监控票务...")
        self.notifier.info(f"开始监控 {self.__class__.__name__} 的票务")

        try:
            while True:
                tickets = self.search_tickets(**search_params)
                if tickets:
                    self.logger.info(f"发现可用票务: {len(tickets)} 张")
                    self.notifier.success(f"发现 {len(tickets)} 张可用票！")
                    return tickets
                else:
                    self.logger.info("暂无可用票务，继续监控...")

                time.sleep(interval)

        except KeyboardInterrupt:
            self.logger.info("用户中断监控")
            self.notifier.info("已停止监控")
        except Exception as e:
            self.logger.error(f"监控过程出错: {e}")
            self.notifier.error(f"监控出错: {e}")

    def run(self, **params):
        """
        执行抢票流程

        Args:
            **params: 抢票参数
        """
        try:
            # 初始化浏览器
            self.init_driver()

            # 登录
            self.logger.info("开始登录...")
            if not self.login():
                self.logger.error("登录失败")
                self.notifier.error("登录失败")
                return False

            self.logger.info("登录成功")

            # 搜索票务
            self.logger.info("开始搜索票务...")
            tickets = self.search_tickets(**params)

            if not tickets:
                self.logger.warning("未找到可用票务")
                self.notifier.warning("未找到可用票务")
                return False

            self.logger.info(f"找到 {len(tickets)} 张票")

            # 预订票务
            self.logger.info("开始预订票务...")
            ticket = tickets[0]  # 选择第一张票
            if not self.book_ticket(ticket):
                self.logger.error("预订失败")
                self.notifier.error("预订失败")
                return False

            self.logger.info("预订成功")

            # 支付订单
            if params.get('auto_pay', False):
                self.logger.info("开始支付订单...")
                if self.pay():
                    self.logger.info("支付成功")
                    self.notifier.success("抢票成功！订单已支付")
                else:
                    self.logger.warning("支付失败，请手动完成支付")
                    self.notifier.warning("订单已创建，请手动完成支付")
            else:
                self.logger.info("已创建订单，请手动支付")
                self.notifier.success("抢票成功！请尽快完成支付")

            return True

        except Exception as e:
            self.logger.error(f"抢票过程出错: {e}", exc_info=True)
            self.notifier.error(f"抢票出错: {e}")
            return False

        finally:
            # 关闭浏览器
            time.sleep(5)  # 等待5秒以便查看结果
            self.close_driver()
