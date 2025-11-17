#!/usr/bin/env python3
"""
多平台抢票工具 - 主程序
"""

import sys
import os
from pathlib import Path
import argparse
import schedule
import time
from datetime import datetime
from typing import Dict, Type

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent))

from src.config_manager import ConfigManager
from src.utils.logger import setup_logger, get_logger
from src.platforms.base_grabber import BaseGrabber
from src.platforms.railway_12306 import Railway12306Grabber
from src.platforms.damai import DamaiGrabber
from src.platforms.motianlun import MotianlunGrabber
from src.platforms.maoyan import MaoyanGrabber
from src.platforms.taopiaopiao import TaopiaoPiaoGrabber


# 平台映射
PLATFORM_MAP: Dict[str, Type[BaseGrabber]] = {
    '12306': Railway12306Grabber,
    'damai': DamaiGrabber,
    'motianlun': MotianlunGrabber,
    'maoyan': MaoyanGrabber,
    'taopiaopiao': TaopiaoPiaoGrabber,
}

PLATFORM_NAMES = {
    '12306': '12306 火车票',
    'damai': '大麦网 演唱会票',
    'motianlun': '摩天轮 演唱会票',
    'maoyan': '猫眼 电影票',
    'taopiaopiao': '淘票票 电影票',
}


class TicketGrabberCLI:
    """抢票工具命令行界面"""

    def __init__(self):
        self.config_manager = ConfigManager()
        self.logger = None
        self._setup_logger()

    def _setup_logger(self):
        """设置日志"""
        log_level = self.config_manager.get_setting('logging', 'level') or 'INFO'
        log_file = self.config_manager.get_setting('logging', 'file')
        self.logger = setup_logger(level=log_level, log_file=log_file)

    def show_menu(self):
        """显示主菜单"""
        print("\n" + "=" * 50)
        print("         多平台抢票工具")
        print("=" * 50)
        print("1. 12306 火车票")
        print("2. 大麦网 演唱会票")
        print("3. 摩天轮 演唱会票")
        print("4. 猫眼 电影票")
        print("5. 淘票票 电影票")
        print("6. 配置管理")
        print("7. 退出")
        print("=" * 50)

    def select_platform(self) -> str:
        """选择平台"""
        platform_list = list(PLATFORM_MAP.keys())

        while True:
            try:
                choice = input("\n请选择平台 (1-7): ").strip()

                if choice == '7':
                    print("感谢使用，再见！")
                    sys.exit(0)
                elif choice == '6':
                    self.config_menu()
                    continue

                choice_num = int(choice)
                if 1 <= choice_num <= 5:
                    platform = platform_list[choice_num - 1]
                    return platform
                else:
                    print("无效的选择，请重新输入")

            except ValueError:
                print("请输入有效的数字")
            except KeyboardInterrupt:
                print("\n\n用户中断操作")
                sys.exit(0)

    def config_menu(self):
        """配置管理菜单"""
        print("\n" + "=" * 50)
        print("         配置管理")
        print("=" * 50)
        print("1. 查看账号配置")
        print("2. 查看系统设置")
        print("3. 返回主菜单")
        print("=" * 50)

        choice = input("请选择 (1-3): ").strip()

        if choice == '1':
            self._show_accounts()
        elif choice == '2':
            self._show_settings()

    def _show_accounts(self):
        """显示账号配置"""
        print("\n当前账号配置:")
        for platform, accounts in self.config_manager.accounts.items():
            print(f"\n{platform}:")
            for i, account in enumerate(accounts, 1):
                username = account.get('username', 'N/A')
                print(f"  {i}. 账号: {username}")

    def _show_settings(self):
        """显示系统设置"""
        print("\n当前系统设置:")
        import yaml
        print(yaml.dump(self.config_manager.settings, allow_unicode=True, default_flow_style=False))

    def get_account(self, platform: str) -> Dict:
        """获取平台账号"""
        accounts = self.config_manager.get_accounts(platform)

        if not accounts:
            self.logger.error(f"未找到 {platform} 平台的账号配置")
            print(f"\n错误: 未找到 {platform} 平台的账号配置")
            print(f"请在 config/accounts.yaml 中配置账号信息")
            return None

        if len(accounts) == 1:
            return accounts[0]

        # 多个账号，让用户选择
        print(f"\n找到 {len(accounts)} 个 {platform} 账号:")
        for i, account in enumerate(accounts, 1):
            print(f"{i}. {account.get('username', 'N/A')}")

        while True:
            try:
                choice = int(input(f"请选择账号 (1-{len(accounts)}): "))
                if 1 <= choice <= len(accounts):
                    return accounts[choice - 1]
                else:
                    print("无效的选择")
            except ValueError:
                print("请输入有效的数字")

    def run_12306(self, account: Dict):
        """运行12306抢票"""
        print("\n" + "=" * 50)
        print("12306 火车票抢票")
        print("=" * 50)

        from_station = input("出发站: ").strip()
        to_station = input("到达站: ").strip()
        train_date = input("出发日期 (YYYY-MM-DD): ").strip()
        train_type = input("车次类型 (可选: G/D/C/K/T/Z, 留空表示所有): ").strip() or None

        monitor = input("是否监控余票? (y/n): ").strip().lower() == 'y'

        grabber = Railway12306Grabber(self.config_manager.settings, account)

        try:
            grabber.init_driver()
            if not grabber.login():
                print("登录失败")
                return

            if monitor:
                grabber.monitor_tickets(
                    interval=5,
                    from_station=from_station,
                    to_station=to_station,
                    train_date=train_date,
                    train_type=train_type
                )
            else:
                grabber.run(
                    from_station=from_station,
                    to_station=to_station,
                    train_date=train_date,
                    train_type=train_type
                )
        finally:
            grabber.close_driver()

    def run_concert(self, platform: str, account: Dict):
        """运行演唱会抢票（大麦网、摩天轮）"""
        platform_name = PLATFORM_NAMES[platform]
        print("\n" + "=" * 50)
        print(f"{platform_name} 抢票")
        print("=" * 50)

        event_url = input("演出详情页URL: ").strip()
        auto_pay = input("是否自动支付? (y/n): ").strip().lower() == 'y'
        monitor = input("是否监控余票? (y/n): ").strip().lower() == 'y'

        GrabberClass = PLATFORM_MAP[platform]
        grabber = GrabberClass(self.config_manager.settings, account)

        try:
            grabber.init_driver()
            if not grabber.login():
                print("登录失败")
                return

            if monitor:
                grabber.monitor_tickets(interval=3, event_url=event_url)

            grabber.run(event_url=event_url, auto_pay=auto_pay)
        finally:
            grabber.close_driver()

    def run_movie(self, platform: str, account: Dict):
        """运行电影票抢票（猫眼、淘票票）"""
        platform_name = PLATFORM_NAMES[platform]
        print("\n" + "=" * 50)
        print(f"{platform_name} 抢票")
        print("=" * 50)

        movie_url = input("电影详情页URL: ").strip()
        city = input("城市 (默认: 北京): ").strip() or "北京"
        auto_pay = input("是否自动支付? (y/n): ").strip().lower() == 'y'

        GrabberClass = PLATFORM_MAP[platform]
        grabber = GrabberClass(self.config_manager.settings, account)

        try:
            grabber.init_driver()
            if not grabber.login():
                print("登录失败")
                return

            grabber.run(movie_url=movie_url, city=city, auto_pay=auto_pay)
        finally:
            grabber.close_driver()

    def run_interactive(self):
        """运行交互式界面"""
        while True:
            try:
                self.show_menu()
                platform = self.select_platform()

                # 验证配置
                if not self.config_manager.validate_config(platform):
                    continue

                # 获取账号
                account = self.get_account(platform)
                if not account:
                    continue

                # 根据平台运行对应的抢票流程
                if platform == '12306':
                    self.run_12306(account)
                elif platform in ['damai', 'motianlun']:
                    self.run_concert(platform, account)
                elif platform in ['maoyan', 'taopiaopiao']:
                    self.run_movie(platform, account)

            except KeyboardInterrupt:
                print("\n\n用户中断操作")
                break
            except Exception as e:
                self.logger.error(f"运行出错: {e}", exc_info=True)
                print(f"\n错误: {e}")
                input("按回车继续...")

    def run_command_line(self, args):
        """运行命令行模式"""
        platform = args.platform

        if platform not in PLATFORM_MAP:
            print(f"错误: 不支持的平台 '{platform}'")
            print(f"支持的平台: {', '.join(PLATFORM_MAP.keys())}")
            return

        # 验证配置
        if not self.config_manager.validate_config(platform):
            return

        # 获取账号
        accounts = self.config_manager.get_accounts(platform)
        if not accounts:
            print(f"错误: 未找到 {platform} 平台的账号配置")
            return

        account = accounts[0]  # 使用第一个账号

        GrabberClass = PLATFORM_MAP[platform]
        grabber = GrabberClass(self.config_manager.settings, account)

        try:
            # 如果指定了定时任务
            if args.schedule:
                schedule_time = args.schedule
                print(f"已设置定时任务: {schedule_time}")

                def job():
                    print(f"\n开始执行定时任务 ({datetime.now()})")
                    grabber.run(**vars(args))

                schedule.every().day.at(schedule_time).do(job)

                print("等待定时任务触发... (Ctrl+C 退出)")
                while True:
                    schedule.run_pending()
                    time.sleep(1)

            # 监控模式
            elif args.monitor:
                grabber.init_driver()
                if grabber.login():
                    grabber.monitor_tickets(**vars(args))
            # 直接运行
            else:
                grabber.run(**vars(args))

        except KeyboardInterrupt:
            print("\n用户中断操作")
        finally:
            grabber.close_driver()


def main():
    """主函数"""
    parser = argparse.ArgumentParser(description='多平台抢票工具')
    parser.add_argument('--platform', type=str, help='平台名称 (12306, damai, motianlun, maoyan, taopiaopiao)')
    parser.add_argument('--monitor', action='store_true', help='监控余票模式')
    parser.add_argument('--schedule', type=str, help='定时执行时间 (HH:MM:SS)')
    parser.add_argument('--url', type=str, help='活动/电影详情页URL')
    parser.add_argument('--from-station', type=str, help='[12306] 出发站')
    parser.add_argument('--to-station', type=str, help='[12306] 到达站')
    parser.add_argument('--train-date', type=str, help='[12306] 出发日期 (YYYY-MM-DD)')
    parser.add_argument('--city', type=str, default='北京', help='[电影] 城市')
    parser.add_argument('--auto-pay', action='store_true', help='自动支付')

    args = parser.parse_args()

    cli = TicketGrabberCLI()

    # 如果指定了平台，使用命令行模式
    if args.platform:
        cli.run_command_line(args)
    # 否则使用交互式模式
    else:
        cli.run_interactive()


if __name__ == '__main__':
    main()
