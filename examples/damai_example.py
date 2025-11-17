#!/usr/bin/env python3
"""
大麦网抢票示例
展示如何抢演唱会票
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager
from src.platforms.damai import DamaiGrabber
from src.utils.logger import setup_logger


def main():
    """主函数"""
    # 初始化配置
    config_manager = ConfigManager()
    setup_logger(level='INFO', log_file='logs/damai_example.log')

    # 获取账号
    accounts = config_manager.get_accounts('damai')
    if not accounts:
        print("错误: 未配置大麦网账号")
        return

    account = accounts[0]

    # 创建抢票器实例
    grabber = DamaiGrabber(config_manager.settings, account)

    # 演出详情页URL（示例，需要替换为实际URL）
    event_url = "https://detail.damai.cn/item.htm?id=123456789"

    try:
        # 初始化浏览器
        grabber.init_driver()

        # 登录
        print("正在登录...")
        if not grabber.login():
            print("登录失败")
            return

        print("登录成功")

        # 监控余票（可选）
        monitor = input("是否监控余票? (y/n): ").strip().lower() == 'y'

        if monitor:
            print("开始监控余票...")
            tickets = grabber.monitor_tickets(interval=3, event_url=event_url)
            if tickets:
                print("发现可购买票务！")
        else:
            # 直接访问并尝试购买
            tickets = grabber.search_tickets(event_url=event_url)

            if not tickets:
                print("暂无可购买票务")
                return

        # 抢票
        print("开始抢票...")
        if grabber.book_ticket(tickets[0]):
            print("抢票成功！")

            # 是否自动支付
            auto_pay = input("是否继续支付? (y/n): ").strip().lower() == 'y'
            if auto_pay:
                grabber.pay()
        else:
            print("抢票失败")

    except KeyboardInterrupt:
        print("\n用户中断操作")
    except Exception as e:
        print(f"出错: {e}")
    finally:
        # 关闭浏览器
        grabber.close_driver()


if __name__ == '__main__':
    main()
