"""
通知工具
支持桌面通知、声音提醒等
"""

import os
import platform
from typing import Optional

try:
    from plyer import notification
    PLYER_AVAILABLE = True
except ImportError:
    PLYER_AVAILABLE = False

from .logger import get_logger

logger = get_logger()


class Notifier:
    """通知器"""

    def __init__(self, enable_desktop: bool = True, enable_sound: bool = True):
        self.enable_desktop = enable_desktop and PLYER_AVAILABLE
        self.enable_sound = enable_sound

        if enable_desktop and not PLYER_AVAILABLE:
            logger.warning("plyer 库未安装，桌面通知功能不可用")

    def notify(self, title: str, message: str, sound: bool = None):
        """
        发送通知

        Args:
            title: 通知标题
            message: 通知内容
            sound: 是否播放声音（None表示使用默认设置）
        """
        logger.info(f"通知: {title} - {message}")

        # 桌面通知
        if self.enable_desktop:
            try:
                notification.notify(
                    title=title,
                    message=message,
                    app_name="抢票工具",
                    timeout=10
                )
            except Exception as e:
                logger.error(f"发送桌面通知失败: {e}")

        # 声音提醒
        play_sound = sound if sound is not None else self.enable_sound
        if play_sound:
            self._play_sound()

    def _play_sound(self):
        """播放提示音"""
        try:
            system = platform.system()
            if system == "Windows":
                import winsound
                winsound.MessageBeep()
            elif system == "Darwin":  # macOS
                os.system('afplay /System/Library/Sounds/Glass.aiff')
            else:  # Linux
                os.system('paplay /usr/share/sounds/freedesktop/stereo/complete.oga 2>/dev/null || echo -e "\a"')
        except Exception as e:
            logger.debug(f"播放声音失败: {e}")

    def success(self, message: str):
        """成功通知"""
        self.notify("✅ 抢票成功", message)

    def error(self, message: str):
        """错误通知"""
        self.notify("❌ 抢票失败", message)

    def warning(self, message: str):
        """警告通知"""
        self.notify("⚠️ 提醒", message)

    def info(self, message: str):
        """信息通知"""
        self.notify("ℹ️ 信息", message, sound=False)
