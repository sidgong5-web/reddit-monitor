# Reddit关键词监控工具

一个强大的Reddit关键词监控和VOC（Voice of Customer）分析工具，支持实时监控、情感分析、词云生成和可分享的HTML报告导出。

## ✨ 功能特性

- 🔍 **关键词监控** - 监控Reddit特定关键词的帖子和评论
- 📊 **VOC分析** - 全面的用户声音分析
  - 情感分析（正面/中性/负面）
  - 关键词提取
  - 主题分类
  - 词云可视化
  - 讨论主题分析
  - 关键词对比
- 📥 **HTML报告导出** - 生成可分享的独立HTML报告
- 📧 **邮件通知** - 发现新结果时自动发送邮件
- ⏰ **定时监控** - 自动定时检查新内容
- 🌐 **Web界面** - 现代化的Web用户界面

## 🚀 快速开始

### 本地运行

1. 克隆仓库
\`\`\`bash
git clone <your-repo-url>
cd reddit-monitor
\`\`\`

2. 安装依赖
\`\`\`bash
cd backend
pip install -r requirements.txt
\`\`\`

3. 启动服务
\`\`\`bash
python app.py
\`\`\`

4. 访问 http://localhost:5000

### 使用方法

1. **配置关键词** - 在「配置」标签页设置要监控的关键词
2. **启动监控** - 在「监控」标签页启动自动监控或手动搜索
3. **查看结果** - 在「结果」标签页查看历史记录
4. **VOC分析** - 在「VOC分析」标签页进行深度分析
5. **导出报告** - 点击「导出HTML报告」生成可分享的报告

## 📦 部署到Render

本项目已配置好Render部署：

1. Fork或推送本仓库到你的GitHub
2. 访问 [Render](https://render.com)
3. 连接你的GitHub仓库
4. Render会自动检测 \`render.yaml\` 并部署

## 🛠️ 技术栈

- **后端**: Python Flask
- **前端**: 原生 HTML/CSS/JavaScript
- **数据获取**: Reddit RSS/JSON API
- **调度**: APScheduler
- **部署**: Render (支持)

## 📝 环境变量

可选的环境变量配置：

- \`PORT\` - 服务器端口（Render自动设置）
- \`FLASK_DEBUG\` - 调试模式（生产环境设为false）
- \`EMAIL_ENABLED\` - 是否启用邮件通知
- \`SMTP_SERVER\` - SMTP服务器地址
- \`SMTP_PORT\` - SMTP端口
- \`SMTP_USERNAME\` - 发件邮箱
- \`SMTP_PASSWORD\` - 邮箱密码
- \`EMAIL_TO\` - 接收邮箱

## 📄 License

MIT License

## 🤝 贡献

欢迎提交 Issue 和 Pull Request！
