#!/usr/bin/env python3
"""
余票监控示例
展示如何持续监控余票，有票时自动抢购
"""

import sys
from pathlib import Path
import time
from datetime import datetime

# 添加项目根目录到路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.config_manager import ConfigManager
from src.platforms.damai import DamaiGrabber
from src.utils.logger import setup_logger


def main():
    """主函数"""
    # 初始化配置
    config_manager = ConfigManager()
    setup_logger(level='INFO', log_file='logs/monitor_example.log')

    # 获取账号
    accounts = config_manager.get_accounts('damai')
    if not accounts:
        print("错误: 未配置大麦网账号")
        return

    account = accounts[0]

    # 演出URL
    event_url = input("请输入演出详情页URL: ").strip()
    if not event_url:
        print("错误: 未提供URL")
        return

    # 监控参数
    check_interval = int(input("检查间隔（秒，默认3）: ").strip() or "3")
    auto_buy = input("发现余票时自动购买? (y/n): ").strip().lower() == 'y'

    # 创建抢票器实例
    grabber = DamaiGrabber(config_manager.settings, account)

    try:
        # 初始化浏览器
        grabber.init_driver()

        # 登录
        print("正在登录...")
        if not grabber.login():
            print("登录失败")
            return

        print("登录成功")
        print(f"\n开始监控余票... (每 {check_interval} 秒检查一次)")
        print("按 Ctrl+C 停止监控\n")

        check_count = 0

        while True:
            check_count += 1
            current_time = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            print(f"[{current_time}] 第 {check_count} 次检查...")

            # 检查余票
            tickets = grabber.search_tickets(event_url=event_url)

            if tickets:
                print("\n" + "=" * 50)
                print("🎉 发现可购买票务！")
                print("=" * 50)

                grabber.notifier.success("发现可购买票务！")

                if auto_buy:
                    print("开始自动抢票...")
                    if grabber.book_ticket(tickets[0]):
                        print("抢票成功！请完成支付")
                        grabber.notifier.success("抢票成功！请尽快完成支付")
                        break
                    else:
                        print("抢票失败，继续监控...")
                else:
                    print("请手动完成购买")
                    break
            else:
                print("暂无余票，继续监控...")

            # 等待下次检查
            time.sleep(check_interval)

    except KeyboardInterrupt:
        print("\n\n用户停止监控")
    except Exception as e:
        print(f"\n出错: {e}")
        grabber.logger.error(f"监控出错: {e}", exc_info=True)
    finally:
        print("\n监控结束")
        # 等待一段时间再关闭浏览器，方便查看结果
        time.sleep(5)
        grabber.close_driver()


if __name__ == '__main__':
    main()
