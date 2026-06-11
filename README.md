# 云游戏自动任务系统

## 项目简介

云游戏自动启动与签到执行系统（Cloud Game Auto Task System）是一个自动化工具，用于自动登录云游戏平台、进入游戏并执行固定交互操作。

## 功能特性

- ✅ 自动登录指定云游戏平台网页
- ✅ 自动保持登录状态（cookie持久化）
- ✅ 自动进入指定游戏详情页
- ✅ 自动点击"开始游戏"
- ✅ 在游戏加载后执行固定交互操作
- ✅ 支持定时执行（适配青龙/cron）
- ✅ 支持 Windows 开发 + Linux（玩客云）运行

## 技术栈

- Python 3.8+
- Selenium
- Firefox 浏览器
- GeckoDriver

## 安装依赖

### Windows 开发环境

1. 安装 Python 3.8+
2. 安装依赖包：
   ```bash
   pip install selenium
   ```
3. 下载对应版本的 GeckoDriver 并放置在项目根目录
4. 安装 Firefox 浏览器

### Linux / 玩客云运行环境

1. 安装 Python 3.8+
2. 安装依赖包：
   ```bash
   pip3 install selenium
   ```
3. 安装 Firefox：
   ```bash
   # Debian/Ubuntu
   apt-get install firefox-esr
   
   # CentOS/RHEL
   yum install firefox
   ```
4. 下载对应版本的 GeckoDriver 并放置在项目根目录

## 配置与使用

### 1. 配置账号密码

系统会按以下优先级获取账号密码：

1. **环境变量**（推荐）：设置 `JIYOUSHE_ACCOUNT` 和 `JIYOUSHE_PASSWORD` 环境变量
2. **配置文件**：创建 `config.json` 文件，内容如下：
   ```json
   {
       "account": "your_username",
       "password": "your_password"
   }
   ```

### 2. 集游社配置

`main.py` 文件已默认配置为集游社的地址：

```python
# 集游社配置
LOGIN_URL = "https://www.jiyoushe.cn/login"
GAME_URL = "https://www.jiyoushe.cn/detail/879"

# 生产环境使用无头模式
headless = False  # 开发时设为False，生产时设为True
```

### 3. 运行程序

运行程序，系统会自动登录并执行任务：

```bash
python main.py
```

首次运行时，系统会自动填写账号密码并登录，成功后保存cookie。后续运行时会直接使用保存的cookie登录，无需重复输入账号密码。

### 4. 青龙面板定时任务

在青龙面板中添加定时任务：

- 命令：`python3 main.py`
- 执行周期：每天1次（或自定义）

## 项目结构

```
.
├── main.py          # 主脚本
├── geckodriver.exe  # Windows 驱动
├── geckodriver      # Linux 驱动
├── cookies.pkl      # 自动生成的cookie文件
└── README.md        # 项目说明
```

## 注意事项

1. **登录变化风险**：网站结构变化可能导致登录失效
2. **DOM变化风险**：按钮文本变化可能导致定位失败
3. **游戏canvas风险**：如果是canvas游戏，普通click可能失效
4. **反自动化检测风险**：可能出现操作失败、页面限制、延迟加载等问题

## 扩展功能

- 自动识别按钮（AI DOM识别）
- OCR验证码处理
- 多账号轮换
- 任务失败自动重试
- 远程监控日志系统
- Web UI 控制面板

## 故障排查

1. **浏览器启动失败**：检查 GeckoDriver 版本是否与 Firefox 匹配
2. **登录失败**：检查登录URL是否正确，网站是否有验证码
3. **开始游戏按钮点击失败**：检查XPath选择器是否正确
4. **游戏加载超时**：调整等待时间

## 许可证

MIT
