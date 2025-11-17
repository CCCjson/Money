"""
配置管理模块
负责加载和管理账号配置、系统设置等
"""

import os
import yaml
from typing import Dict, List, Any
from pathlib import Path


class ConfigManager:
    """配置管理器"""

    def __init__(self, base_dir: str = None):
        if base_dir is None:
            base_dir = Path(__file__).parent.parent
        self.base_dir = Path(base_dir)
        self.config_dir = self.base_dir / "config"
        self.accounts_file = self.config_dir / "accounts.yaml"
        self.settings_file = self.config_dir / "settings.yaml"

        # 确保配置目录存在
        self.config_dir.mkdir(exist_ok=True)

        # 加载配置
        self.accounts = self._load_accounts()
        self.settings = self._load_settings()

    def _load_yaml(self, file_path: Path) -> Dict:
        """加载YAML配置文件"""
        if not file_path.exists():
            return {}

        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                return yaml.safe_load(f) or {}
        except Exception as e:
            print(f"加载配置文件 {file_path} 失败: {e}")
            return {}

    def _load_accounts(self) -> Dict[str, List[Dict]]:
        """加载账号配置"""
        accounts = self._load_yaml(self.accounts_file)
        if not accounts:
            print(f"警告: 账号配置文件不存在或为空: {self.accounts_file}")
            print(f"请复制 {self.config_dir}/accounts.yaml.example 为 accounts.yaml 并填入账号信息")
        return accounts

    def _load_settings(self) -> Dict:
        """加载系统设置"""
        settings = self._load_yaml(self.settings_file)
        if not settings:
            # 使用默认配置
            settings = self._get_default_settings()
        return settings

    def _get_default_settings(self) -> Dict:
        """获取默认配置"""
        return {
            'notification': {
                'desktop': True,
                'sound': True,
                'methods': ['desktop']
            },
            'browser': {
                'type': 'chrome',
                'headless': False,
                'driver_path': ''
            },
            'retry': {
                'max_attempts': 100,
                'interval': 0.5,
                'timeout': 10
            },
            'logging': {
                'level': 'INFO',
                'file': 'logs/ticket_grabber.log'
            },
            'captcha': {
                'auto_recognize': True,
                'manual_input': True,
                'save_path': 'screenshots/'
            }
        }

    def get_accounts(self, platform: str) -> List[Dict]:
        """获取指定平台的账号列表"""
        return self.accounts.get(platform, [])

    def get_setting(self, *keys) -> Any:
        """获取设置项，支持多级键访问"""
        result = self.settings
        for key in keys:
            if isinstance(result, dict):
                result = result.get(key)
            else:
                return None
        return result

    def save_accounts(self, accounts: Dict[str, List[Dict]]):
        """保存账号配置"""
        try:
            with open(self.accounts_file, 'w', encoding='utf-8') as f:
                yaml.dump(accounts, f, allow_unicode=True, default_flow_style=False)
            self.accounts = accounts
            print(f"账号配置已保存到: {self.accounts_file}")
        except Exception as e:
            print(f"保存账号配置失败: {e}")

    def save_settings(self, settings: Dict):
        """保存系统设置"""
        try:
            with open(self.settings_file, 'w', encoding='utf-8') as f:
                yaml.dump(settings, f, allow_unicode=True, default_flow_style=False)
            self.settings = settings
            print(f"系统设置已保存到: {self.settings_file}")
        except Exception as e:
            print(f"保存系统设置失败: {e}")

    def validate_config(self, platform: str = None) -> bool:
        """验证配置是否有效"""
        if platform:
            accounts = self.get_accounts(platform)
            if not accounts:
                print(f"错误: 未找到 {platform} 平台的账号配置")
                return False

            for i, account in enumerate(accounts):
                if 'username' not in account or 'password' not in account:
                    print(f"错误: {platform} 第 {i+1} 个账号配置不完整")
                    return False

        return True
