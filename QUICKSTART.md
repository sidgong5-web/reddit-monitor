# 快速开始指南

## 3步启动Reddit监控工具

### 步骤1: 安装依赖

```bash
cd ~/reddit-monitor/backend
pip3 install -r requirements.txt
```

### 步骤2: 启动服务

```bash
# 使用启动脚本（推荐）
cd ~/reddit-monitor
./start.sh

# 或手动启动
cd ~/reddit-monitor/backend
python3 app.py
```

### 步骤3: 打开浏览器

访问：http://localhost:5000

## 首次使用配置

### 选项A: 使用Reddit API（推荐，功能完整）

1. 访问 https://www.reddit.com/prefs/apps
2. 点击 "create another app"
3. 填写：
   - name: 随意（如 MyMonitor）
   - 选择 "script"
   - redirect uri: http://localhost:8080
4. 创建后复制 client_id 和 secret
5. 在Web界面的"配置"页面输入这两个值
6. 点击"连接Reddit API"

### 选项B: 只读模式（快速体验）

直接在"配置"页面留空API凭证，点击"连接Reddit API"使用只读模式

## 开始监控

1. 在"配置"页面输入关键词（每行一个）
   ```
   Python
   机器学习
   人工智能
   ```

2. （可选）指定要监控的subreddit
   ```
   Python
   MachineLearning
   learnprogramming
   ```

3. 选择监控内容类型（帖子/评论）

4. 设置检查间隔（建议60秒以上）

5. 点击"保存配置"

6. 切换到"监控"标签页

7. 点击"启动监控"或"立即搜索"

## 查看结果

- "监控"标签页：查看最新发现
- "结果"标签页：查看完整历史记录

## 可选：配置邮件通知

编辑 `~/reddit-monitor/.env` 文件：

```bash
EMAIL_ENABLED=true
SMTP_SERVER=smtp.gmail.com
SMTP_PORT=587
SMTP_USERNAME=your_email@gmail.com
SMTP_PASSWORD=your_app_password
EMAIL_TO=recipient@example.com
```

重启服务器生效。

## 常用命令

```bash
# 启动
cd ~/reddit-monitor && ./start.sh

# 停止（Ctrl+C）

# 查看日志
# 终端会实时显示监控日志
```

## 需要帮助？

查看完整文档：`README.md`
