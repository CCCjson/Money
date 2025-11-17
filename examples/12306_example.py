#!/usr/bin/env python3
"""
12306 火车票抢票示例
展示如何在Python代码中使用抢票工具
"""

import sys
from pathlib import Path

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager
from src.platforms.railway_12306 import Railway12306Grabber
from src.utils.logger import setup_logger


def main():
    """主函数"""
    # 初始化配置
    config_manager = ConfigManager()
    setup_logger(level='INFO', log_file='logs/12306_example.log')

    # 获取账号
    accounts = config_manager.get_accounts('12306')
    if not accounts:
        print("错误: 未配置12306账号")
        return

    account = accounts[0]  # 使用第一个账号

    # 创建抢票器实例
    grabber = Railway12306Grabber(config_manager.settings, account)

    try:
        # 初始化浏览器
        grabber.init_driver()

        # 登录
        print("正在登录...")
        if not grabber.login():
            print("登录失败")
            return

        print("登录成功")

        # 搜索车票
        print("正在搜索车票...")
        tickets = grabber.search_tickets(
            from_station="北京",
            to_station="上海",
            train_date="2024-12-01",
            train_type="G"  # 只搜索高铁
        )

        if not tickets:
            print("未找到可用车票")
            return

        print(f"找到 {len(tickets)} 个车次:")
        for i, ticket in enumerate(tickets, 1):
            print(f"{i}. {ticket['train_code']} "
                  f"{ticket['start_time']}-{ticket['arrive_time']} "
                  f"历时{ticket['duration']}")

        # 预订第一张票
        print("\n开始预订...")
        if grabber.book_ticket(tickets[0]):
            print("预订成功，请在浏览器中完成支付")
        else:
            print("预订失败")

    except KeyboardInterrupt:
        print("\n用户中断操作")
    except Exception as e:
        print(f"出错: {e}")
    finally:
        # 关闭浏览器
        grabber.close_driver()


if __name__ == '__main__':
    main()
