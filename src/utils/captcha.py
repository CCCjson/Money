"""
验证码识别工具
"""

import os
from pathlib import Path
from typing import Optional
from PIL import Image

try:
    import ddddocr
    DDDDOCR_AVAILABLE = True
except ImportError:
    DDDDOCR_AVAILABLE = False

from .logger import get_logger

logger = get_logger()


class CaptchaRecognizer:
    """验证码识别器"""

    def __init__(self, auto_recognize: bool = True, save_path: str = "screenshots"):
        self.auto_recognize = auto_recognize and DDDDOCR_AVAILABLE
        self.save_path = Path(save_path)
        self.save_path.mkdir(parents=True, exist_ok=True)

        # 初始化OCR引擎
        if self.auto_recognize:
            try:
                self.ocr = ddddocr.DdddOcr(show_ad=False)
                logger.info("验证码识别引擎初始化成功")
            except Exception as e:
                logger.error(f"验证码识别引擎初始化失败: {e}")
                self.auto_recognize = False
        else:
            self.ocr = None
            if auto_recognize:
                logger.warning("ddddocr 库未安装，自动识别功能不可用")

    def recognize(self, image_data: bytes, save_name: str = None) -> Optional[str]:
        """
        识别验证码

        Args:
            image_data: 图片数据（bytes）
            save_name: 保存的文件名

        Returns:
            识别结果，失败返回 None
        """
        # 保存验证码图片
        if save_name:
            image_path = self.save_path / save_name
            try:
                with open(image_path, 'wb') as f:
                    f.write(image_data)
                logger.info(f"验证码图片已保存: {image_path}")
            except Exception as e:
                logger.error(f"保存验证码图片失败: {e}")

        # 自动识别
        if self.auto_recognize and self.ocr:
            try:
                result = self.ocr.classification(image_data)
                logger.info(f"验证码识别结果: {result}")
                return result
            except Exception as e:
                logger.error(f"验证码识别失败: {e}")

        return None

    def recognize_from_file(self, image_path: str) -> Optional[str]:
        """
        从文件识别验证码

        Args:
            image_path: 图片文件路径

        Returns:
            识别结果，失败返回 None
        """
        try:
            with open(image_path, 'rb') as f:
                image_data = f.read()
            return self.recognize(image_data)
        except Exception as e:
            logger.error(f"读取验证码图片失败: {e}")
            return None

    def manual_input(self, image_path: str = None) -> str:
        """
        手动输入验证码

        Args:
            image_path: 图片文件路径（用于提示）

        Returns:
            用户输入的验证码
        """
        if image_path:
            print(f"验证码图片已保存到: {image_path}")
            print("请查看图片并输入验证码")

        captcha = input("请输入验证码: ").strip()
        return captcha
