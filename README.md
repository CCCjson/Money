# 多平台抢票工具

一个支持多个平台的自动抢票工具，仅供个人合法购票使用。

## 支持平台

- 🚄 12306 火车票
- 🎤 大麦网 演唱会票
- 🎪 摩天轮 演唱会票
- 🎬 猫眼 电影票
- 🎫 淘票票 电影票

## 功能特性

- ✅ 多账号支持
- ✅ 自动登录
- ✅ 定时抢票（开售时自动购买）
- ✅ 余票监控（有票时通知）
- ✅ 自动支付
- ✅ 验证码自动识别
- ✅ 桌面通知提醒
- ✅ 命令行操作

## 安装步骤

### 1. 克隆项目

```bash
git clone <repository_url>
cd Money
```

### 2. 安装依赖

```bash
pip install -r requirements.txt
```

### 3. 配置账号信息

```bash
# 复制配置文件模板
cp config/accounts.yaml.example config/accounts.yaml
cp config/settings.yaml.example config/settings.yaml

# 编辑 config/accounts.yaml 填入你的账号信息
# 编辑 config/settings.yaml 调整工具设置
```

### 4. 安装浏览器驱动

工具会自动下载对应的浏览器驱动，确保你已安装 Chrome 或 Firefox 浏览器。

## 使用方法

### 命令行界面

```bash
# 启动主程序
python main.py

# 查看帮助
python main.py --help

# 指定平台抢票
python main.py --platform 12306

# 监控余票
python main.py --platform damai --monitor

# 定时抢票（在指定时间开始抢票）
python main.py --platform damai --schedule "2024-12-01 10:00:00"
```

### 交互式菜单

运行 `python main.py` 后会进入交互式菜单：

```
====== 多平台抢票工具 ======
1. 12306 火车票
2. 大麦网 演唱会票
3. 摩天轮 演唱会票
4. 猫眼 电影票
5. 淘票票 电影票
6. 配置管理
7. 退出
请选择平台 (1-7):
```

## 配置说明

### 账号配置 (config/accounts.yaml)

为每个平台配置一个或多个账号：

```yaml
12306:
  - username: "your_phone_number"
    password: "your_password"

damai:
  - username: "your_phone_number"
    password: "your_password"
```

### 系统配置 (config/settings.yaml)

- `notification`: 通知设置
- `browser`: 浏览器设置
- `retry`: 重试策略
- `logging`: 日志配置
- `captcha`: 验证码处理

## 注意事项

⚠️ **重要提醒**

1. 本工具仅供个人学习和合法购票使用
2. 请遵守各平台的服务条款和购票规则
3. 不要用于商业用途或恶意刷票
4. 账号信息请妥善保管，不要泄露给他人
5. 自动支付功能请谨慎使用，确保账户安全

## 常见问题

**Q: 验证码识别失败怎么办？**
A: 工具会自动保存验证码图片到 screenshots 目录，识别失败时可以手动输入。

**Q: 登录失败怎么办？**
A: 检查账号密码是否正确，部分平台可能需要扫码登录，工具会提示操作。

**Q: 抢票成功率如何？**
A: 成功率取决于网络速度、服务器响应和票源情况，工具会尽最大努力提高成功率。

## 技术栈

- Python 3.8+
- Selenium (浏览器自动化)
- Requests (HTTP请求)
- BeautifulSoup4 (HTML解析)
- ddddocr (验证码识别)
- Schedule (定时任务)

## 许可证

本项目仅供学习交流使用，使用者需自行承担使用本工具的风险和责任。

## 免责声明

本工具仅供技术学习和个人合法购票使用，严禁用于任何非法用途。使用本工具所产生的一切后果由使用者自行承担，开发者不承担任何法律责任。
