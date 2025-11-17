#!/usr/bin/env python3
"""
配置测试脚本
用于验证配置文件是否正确
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))

from src.config_manager import ConfigManager
from colorama import Fore, Style, init

init(autoreset=True)


def print_success(msg):
    print(f"{Fore.GREEN}✓ {msg}{Style.RESET_ALL}")


def print_error(msg):
    print(f"{Fore.RED}✗ {msg}{Style.RESET_ALL}")


def print_warning(msg):
    print(f"{Fore.YELLOW}⚠ {msg}{Style.RESET_ALL}")


def print_info(msg):
    print(f"{Fore.CYAN}ℹ {msg}{Style.RESET_ALL}")


def main():
    """主函数"""
    print("\n" + "=" * 60)
    print("         配置文件检查")
    print("=" * 60 + "\n")

    # 初始化配置管理器
    try:
        config_manager = ConfigManager()
        print_success("配置管理器初始化成功")
    except Exception as e:
        print_error(f"配置管理器初始化失败: {e}")
        return

    # 检查配置文件
    print("\n" + "-" * 60)
    print("检查配置文件...")
    print("-" * 60)

    accounts_file = config_manager.accounts_file
    settings_file = config_manager.settings_file

    if accounts_file.exists():
        print_success(f"账号配置文件存在: {accounts_file}")
    else:
        print_warning(f"账号配置文件不存在: {accounts_file}")
        print_info(f"请复制 {accounts_file}.example 并填入账号信息")

    if settings_file.exists():
        print_success(f"系统设置文件存在: {settings_file}")
    else:
        print_warning(f"系统设置文件不存在: {settings_file}")
        print_info("将使用默认配置")

    # 检查账号配置
    print("\n" + "-" * 60)
    print("检查账号配置...")
    print("-" * 60)

    platforms = ['12306', 'damai', 'motianlun', 'maoyan', 'taopiaopiao']
    platform_names = {
        '12306': '12306 火车票',
        'damai': '大麦网',
        'motianlun': '摩天轮',
        'maoyan': '猫眼',
        'taopiaopiao': '淘票票'
    }

    for platform in platforms:
        accounts = config_manager.get_accounts(platform)
        if accounts:
            print_success(f"{platform_names[platform]}: 已配置 {len(accounts)} 个账号")
            for i, account in enumerate(accounts, 1):
                username = account.get('username', 'N/A')
                has_password = 'password' in account and account['password']
                if has_password:
                    print(f"  {i}. {username} (密码已设置)")
                else:
                    print_warning(f"  {i}. {username} (未设置密码)")
        else:
            print_warning(f"{platform_names[platform]}: 未配置账号")

    # 检查系统设置
    print("\n" + "-" * 60)
    print("检查系统设置...")
    print("-" * 60)

    # 通知设置
    notification = config_manager.get_setting('notification')
    if notification:
        desktop = notification.get('desktop', False)
        sound = notification.get('sound', False)
        print(f"通知设置: 桌面通知={desktop}, 声音提醒={sound}")

    # 浏览器设置
    browser = config_manager.get_setting('browser')
    if browser:
        browser_type = browser.get('type', 'chrome')
        headless = browser.get('headless', False)
        print(f"浏览器设置: {browser_type}, 无头模式={headless}")

    # 重试设置
    retry = config_manager.get_setting('retry')
    if retry:
        max_attempts = retry.get('max_attempts', 100)
        interval = retry.get('interval', 0.5)
        print(f"重试设置: 最大尝试={max_attempts}, 间隔={interval}秒")

    # 日志设置
    logging_config = config_manager.get_setting('logging')
    if logging_config:
        level = logging_config.get('level', 'INFO')
        log_file = logging_config.get('file', 'logs/ticket_grabber.log')
        print(f"日志设置: 级别={level}, 文件={log_file}")

    # 验证码设置
    captcha = config_manager.get_setting('captcha')
    if captcha:
        auto_recognize = captcha.get('auto_recognize', True)
        manual_input = captcha.get('manual_input', True)
        print(f"验证码设置: 自动识别={auto_recognize}, 手动输入={manual_input}")

    # 检查依赖
    print("\n" + "-" * 60)
    print("检查Python依赖...")
    print("-" * 60)

    required_packages = [
        'requests',
        'selenium',
        'beautifulsoup4',
        'lxml',
        'pillow',
        'pyyaml',
        'colorama',
        'schedule',
        'plyer',
        'python-dotenv',
        'click',
        'fake_useragent',
        'webdriver_manager',
    ]

    optional_packages = [
        'ddddocr',  # 验证码识别
    ]

    for package in required_packages:
        try:
            __import__(package.replace('-', '_'))
            print_success(f"{package}")
        except ImportError:
            print_error(f"{package} (未安装)")

    for package in optional_packages:
        try:
            __import__(package.replace('-', '_'))
            print_success(f"{package} (可选)")
        except ImportError:
            print_warning(f"{package} (可选，未安装)")

    # 总结
    print("\n" + "=" * 60)
    print("检查完成！")
    print("=" * 60)

    if not config_manager.accounts:
        print_warning("\n未配置任何账号，请先配置账号信息：")
        print_info(f"1. 复制 {accounts_file}.example 为 {accounts_file}")
        print_info("2. 编辑文件并填入你的账号信息")
        print_info("3. 再次运行此脚本验证配置")
    else:
        print_success("\n配置正常，可以开始使用抢票工具了！")
        print_info("\n运行以下命令启动抢票工具：")
        print_info("  python main.py")


if __name__ == '__main__':
    main()
