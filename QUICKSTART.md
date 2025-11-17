# 快速开始指南

## 1. 环境准备

### 安装Python依赖

```bash
pip install -r requirements.txt
```

### 安装浏览器

确保你的系统已安装 Chrome 或 Firefox 浏览器。工具会自动下载对应的驱动程序。

## 2. 配置账号

### 复制配置文件

```bash
cp config/accounts.yaml.example config/accounts.yaml
cp config/settings.yaml.example config/settings.yaml
```

### 编辑账号配置

编辑 `config/accounts.yaml`，填入你的账号信息：

```yaml
# 12306账号配置
12306:
  - username: "13800138000"
    password: "your_password"

# 大麦网账号配置
damai:
  - username: "13800138000"
    password: "your_password"

# 其他平台同理...
```

## 3. 使用方法

### 方式一：交互式菜单（推荐新手）

直接运行主程序，进入交互式菜单：

```bash
python main.py
```

然后按照菜单提示操作即可。

### 方式二：命令行模式（推荐熟练用户）

#### 12306 火车票

```bash
# 搜索并抢票
python main.py --platform 12306 \
  --from-station 北京 \
  --to-station 上海 \
  --train-date 2024-12-01

# 监控余票
python main.py --platform 12306 \
  --from-station 北京 \
  --to-station 上海 \
  --train-date 2024-12-01 \
  --monitor

# 定时抢票（在指定时间自动开始）
python main.py --platform 12306 \
  --from-station 北京 \
  --to-station 上海 \
  --train-date 2024-12-01 \
  --schedule "10:00:00"
```

#### 大麦网 演唱会票

```bash
# 抢票
python main.py --platform damai \
  --url "https://detail.damai.cn/item.htm?id=xxxxx"

# 监控余票
python main.py --platform damai \
  --url "https://detail.damai.cn/item.htm?id=xxxxx" \
  --monitor

# 自动支付
python main.py --platform damai \
  --url "https://detail.damai.cn/item.htm?id=xxxxx" \
  --auto-pay
```

#### 摩天轮 演唱会票

```bash
python main.py --platform motianlun \
  --url "https://www.tking.cn/xxx"
```

#### 猫眼 电影票

```bash
python main.py --platform maoyan \
  --url "https://maoyan.com/films/xxxxx" \
  --city 北京
```

#### 淘票票 电影票

```bash
python main.py --platform taopiaopiao \
  --url "https://www.taopiaopiao.com/xxx" \
  --city 上海
```

## 4. 常见问题

### Q: 登录失败怎么办？

A:
1. 检查账号密码是否正确
2. 某些平台需要扫码登录，工具会提示你在浏览器中操作
3. 首次登录成功后会保存 cookies，下次可以快速登录

### Q: 验证码识别失败？

A:
1. 验证码图片会自动保存到 `screenshots/` 目录
2. 识别失败时可以手动查看图片并输入
3. 12306 的图片验证码需要手动点选

### Q: 如何提高抢票成功率？

A:
1. 使用定时功能，在开售前准备好
2. 使用监控模式，有票时立即通知
3. 确保网络连接稳定
4. 可以配置多个账号同时抢票

### Q: 支持自动支付吗？

A:
- 工具支持自动支付功能（使用 `--auto-pay` 参数）
- 但出于安全考虑，建议手动完成支付
- 大部分平台需要扫码或输入密码才能完成支付

### Q: 浏览器驱动下载失败？

A:
1. 检查网络连接
2. 可以手动下载驱动并在 `config/settings.yaml` 中指定路径
3. Chrome 驱动下载地址: https://chromedriver.chromium.org/
4. Firefox 驱动下载地址: https://github.com/mozilla/geckodriver/releases

## 5. 高级配置

### 修改系统设置

编辑 `config/settings.yaml` 可以修改：

- 通知方式
- 浏览器类型（Chrome/Firefox）
- 是否使用无头模式
- 重试次数和间隔
- 日志级别

### 多账号配置

在 `config/accounts.yaml` 中为每个平台配置多个账号，工具会让你选择使用哪个账号。

## 6. 注意事项

⚠️ **重要提醒**

1. 本工具仅供个人学习和合法购票使用
2. 请遵守各平台的服务条款
3. 不要用于商业用途或恶意刷票
4. 账号信息请妥善保管
5. 自动支付功能请谨慎使用

## 7. 获取帮助

```bash
# 查看命令行帮助
python main.py --help
```

遇到问题可以查看日志文件：`logs/ticket_grabber.log`
