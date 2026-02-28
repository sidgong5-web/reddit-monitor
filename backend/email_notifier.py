import smtplib
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from typing import List, Dict
from config import Config

class EmailNotifier:
    def __init__(self):
        self.enabled = Config.EMAIL_ENABLED
        self.smtp_server = Config.SMTP_SERVER
        self.smtp_port = Config.SMTP_PORT
        self.username = Config.SMTP_USERNAME
        self.password = Config.SMTP_PASSWORD
        self.to_email = Config.EMAIL_TO

    def send_notification(self, results: List[Dict]) -> bool:
        """发送邮件通知"""
        if not self.enabled or not results:
            return False

        if not all([self.username, self.password, self.to_email]):
            print("邮件配置不完整，跳过发送")
            return False

        try:
            # 创建邮件内容
            msg = MIMEMultipart('alternative')
            msg['Subject'] = f'Reddit关键词监控 - 发现{len(results)}条新结果'
            msg['From'] = self.username
            msg['To'] = self.to_email

            # 生成HTML内容
            html_content = self._generate_html(results)
            html_part = MIMEText(html_content, 'html')
            msg.attach(html_part)

            # 发送邮件
            with smtplib.SMTP(self.smtp_server, self.smtp_port) as server:
                server.starttls()
                server.login(self.username, self.password)
                server.send_message(msg)

            print(f"邮件通知已发送: {len(results)}条结果")
            return True

        except Exception as e:
            print(f"发送邮件失败: {e}")
            return False

    def _generate_html(self, results: List[Dict]) -> str:
        """生成HTML邮件内容"""
        html = """
        <html>
        <head>
            <style>
                body { font-family: Arial, sans-serif; }
                .result {
                    border: 1px solid #ddd;
                    padding: 15px;
                    margin: 10px 0;
                    border-radius: 5px;
                    background-color: #f9f9f9;
                }
                .type {
                    display: inline-block;
                    padding: 3px 8px;
                    border-radius: 3px;
                    font-size: 12px;
                    font-weight: bold;
                    margin-right: 10px;
                }
                .type-post { background-color: #4CAF50; color: white; }
                .type-comment { background-color: #2196F3; color: white; }
                .keyword {
                    background-color: #ffeb3b;
                    padding: 2px 5px;
                    border-radius: 3px;
                }
                .meta { color: #666; font-size: 13px; }
                a { color: #1976D2; text-decoration: none; }
                a:hover { text-decoration: underline; }
            </style>
        </head>
        <body>
            <h2>Reddit关键词监控报告</h2>
            <p>发现 <strong>{}</strong> 条新结果</p>
        """.format(len(results))

        for result in results:
            type_class = 'type-post' if result['type'] == 'post' else 'type-comment'
            type_text = '帖子' if result['type'] == 'post' else '评论'

            html += f"""
            <div class="result">
                <div>
                    <span class="type {type_class}">{type_text}</span>
                    <span class="keyword">关键词: {result['keyword']}</span>
                </div>
                <h3>{result.get('title', '评论内容')}</h3>
                <p>{result['content'][:200]}{'...' if len(result['content']) > 200 else ''}</p>
                <div class="meta">
                    <strong>作者:</strong> {result['author']} |
                    <strong>Subreddit:</strong> r/{result['subreddit']} |
                    <strong>得分:</strong> {result['score']} |
                    <strong>时间:</strong> {result['created_utc']}
                </div>
                <p><a href="{result['url']}" target="_blank">查看详情 →</a></p>
            </div>
            """

        html += """
        </body>
        </html>
        """

        return html
