from flask import Flask, jsonify, request, send_from_directory, make_response
from flask_cors import CORS
from apscheduler.schedulers.background import BackgroundScheduler
import json
import os
from datetime import datetime
from config import Config
from reddit_monitor import RedditMonitor
from reddit_rss import RedditRSS
from email_notifier import EmailNotifier
from voc_analyzer import VOCAnalyzer
from report_generator import ReportGenerator

app = Flask(__name__, static_folder='../frontend')
CORS(app)

# 初始化
monitor = RedditMonitor()
rss_monitor = RedditRSS()  # RSS方式，无需API
notifier = EmailNotifier()
voc_analyzer = VOCAnalyzer()  # VOC分析器
report_generator = ReportGenerator()  # 报告生成器
scheduler = BackgroundScheduler()
monitoring_active = False
use_rss = True  # 默认使用RSS方式

# 确保数据目录存在
os.makedirs(Config.DATA_DIR, exist_ok=True)

def load_config():
    """加载监控配置"""
    if os.path.exists(Config.CONFIG_FILE):
        with open(Config.CONFIG_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return {
        'keywords': [],
        'subreddits': [],
        'search_posts': True,
        'search_comments': True,
        'check_interval': Config.CHECK_INTERVAL
    }

def save_config(config_data):
    """保存监控配置"""
    with open(Config.CONFIG_FILE, 'w', encoding='utf-8') as f:
        json.dump(config_data, f, indent=2)

def load_results():
    """加载历史结果"""
    if os.path.exists(Config.RESULTS_FILE):
        with open(Config.RESULTS_FILE, 'r', encoding='utf-8') as f:
            return json.load(f)
    return []

def save_results(results):
    """保存结果"""
    with open(Config.RESULTS_FILE, 'w', encoding='utf-8') as f:
        json.dump(results, f, indent=2, ensure_ascii=False)

def scheduled_check():
    """定时检查任务"""
    print(f"[{datetime.now().strftime('%Y-%m-%d %H:%M:%S')}] 执行定时检查...")

    config = load_config()
    keywords = config.get('keywords', [])
    subreddits = config.get('subreddits', [])

    if not keywords:
        print("没有配置关键词，跳过检查")
        return

    try:
        new_results = []

        # 使用RSS方式抓取
        if subreddits:
            # 搜索特定subreddit
            for subreddit in subreddits:
                results = rss_monitor.search_subreddit(subreddit, keywords, limit=25)
                new_results.extend(results)
                print(f"从 r/{subreddit} 获取到 {len(results)} 条结果")
        else:
            # 全站搜索
            results = rss_monitor.search_all(keywords, limit=25)
            new_results.extend(results)
            print(f"全站搜索获取到 {len(results)} 条结果")

        if new_results:
            print(f"总共发现 {len(new_results)} 条新结果")

            # 保存到历史记录
            all_results = load_results()
            all_results.extend(new_results)
            # 只保留最近1000条
            all_results = all_results[-1000:]
            save_results(all_results)

            # 发送邮件通知
            notifier.send_notification(new_results)
        else:
            print("未发现新结果")

    except Exception as e:
        print(f"定时检查出错: {e}")

@app.route('/')
def index():
    """主页"""
    return send_from_directory('../frontend', 'index.html')

@app.route('/style.css')
def serve_css():
    """提供CSS文件"""
    return send_from_directory('../frontend', 'style.css')

@app.route('/app.js')
def serve_js():
    """提供JS文件"""
    return send_from_directory('../frontend', 'app.js')

@app.route('/api/status', methods=['GET'])
def get_status():
    """获取监控状态"""
    config = load_config()
    return jsonify({
        'active': monitoring_active,
        'reddit_connected': True,  # RSS模式始终可用
        'email_enabled': notifier.enabled,
        'config': config,
        'mode': 'RSS'  # 标识使用RSS模式
    })

@app.route('/api/config', methods=['GET', 'POST'])
def handle_config():
    """获取或更新配置"""
    if request.method == 'GET':
        return jsonify(load_config())

    elif request.method == 'POST':
        config_data = request.json
        save_config(config_data)

        # 更新定时任务
        global monitoring_active
        if monitoring_active:
            scheduler.remove_all_jobs()
            interval = config_data.get('check_interval', Config.CHECK_INTERVAL)
            scheduler.add_job(
                scheduled_check,
                'interval',
                seconds=interval,
                id='monitor_job'
            )

        return jsonify({'success': True, 'message': '配置已保存'})

@app.route('/api/reddit/init', methods=['POST'])
def init_reddit():
    """初始化Reddit连接"""
    data = request.json
    client_id = data.get('client_id', '')
    client_secret = data.get('client_secret', '')

    try:
        success = monitor.initialize_reddit(client_id, client_secret)
        return jsonify({
            'success': success,
            'message': 'Reddit API连接成功' if success else 'Reddit API连接失败'
        })
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/start', methods=['POST'])
def start_monitoring():
    """启动监控"""
    global monitoring_active

    config = load_config()
    if not config.get('keywords'):
        return jsonify({'success': False, 'message': '请先配置关键词'}), 400

    if monitoring_active:
        return jsonify({'success': False, 'message': '监控已在运行中'}), 400

    try:
        interval = config.get('check_interval', Config.CHECK_INTERVAL)
        scheduler.add_job(
            scheduled_check,
            'interval',
            seconds=interval,
            id='monitor_job'
        )

        if not scheduler.running:
            scheduler.start()

        monitoring_active = True

        # 立即执行一次检查
        scheduled_check()

        return jsonify({'success': True, 'message': '监控已启动(RSS模式)'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/monitor/stop', methods=['POST'])
def stop_monitoring():
    """停止监控"""
    global monitoring_active

    if not monitoring_active:
        return jsonify({'success': False, 'message': '监控未在运行'}), 400

    try:
        scheduler.remove_all_jobs()
        monitoring_active = False
        return jsonify({'success': True, 'message': '监控已停止'})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/search', methods=['POST'])
def manual_search():
    """手动搜索"""
    data = request.json
    keywords = data.get('keywords', [])
    subreddits = data.get('subreddits', [])

    if not keywords:
        return jsonify({'success': False, 'message': '请提供关键词'}), 400

    try:
        results = []

        # 使用RSS方式抓取（无需API）
        if subreddits:
            # 搜索特定subreddit
            for subreddit in subreddits:
                sub_results = rss_monitor.search_subreddit(subreddit, keywords, limit=25)
                results.extend(sub_results)
        else:
            # 全站搜索
            results = rss_monitor.search_all(keywords, limit=25)

        # 保存结果
        if results:
            all_results = load_results()
            all_results.extend(results)
            all_results = all_results[-1000:]
            save_results(all_results)

        return jsonify({'success': True, 'results': results, 'count': len(results)})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/results', methods=['GET'])
def get_results():
    """获取历史结果"""
    limit = request.args.get('limit', type=int, default=100)
    results = load_results()
    return jsonify({'results': results[-limit:], 'total': len(results)})

@app.route('/api/results/clear', methods=['POST'])
def clear_results():
    """清除历史结果"""
    save_results([])
    return jsonify({'success': True, 'message': '历史记录已清除'})

@app.route('/api/analyze', methods=['POST'])
def analyze_results():
    """VOC分析"""
    data = request.json
    results = data.get('results', [])

    if not results:
        # 如果没有提供results，使用历史记录
        results = load_results()

    if not results:
        return jsonify({'success': False, 'message': '没有数据可分析'}), 400

    try:
        analysis = voc_analyzer.analyze(results)
        return jsonify({'success': True, 'analysis': analysis})
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

@app.route('/api/export', methods=['POST'])
def export_report():
    """导出VOC分析报告为HTML"""
    data = request.json
    results = data.get('results', [])

    if not results:
        # 如果没有提供results，使用历史记录
        results = load_results()

    if not results:
        return jsonify({'success': False, 'message': '没有数据可导出'}), 400

    try:
        # 执行分析
        analysis = voc_analyzer.analyze(results)

        # 生成HTML报告
        html_content = report_generator.generate_html_report(analysis)

        # 创建响应
        response = make_response(html_content)
        response.headers['Content-Type'] = 'text/html; charset=utf-8'
        response.headers['Content-Disposition'] = f'attachment; filename=reddit_voc_report_{datetime.now().strftime("%Y%m%d_%H%M%S")}.html'

        return response
    except Exception as e:
        return jsonify({'success': False, 'message': str(e)}), 500

if __name__ == '__main__':
    print("=" * 60)
    print("Reddit关键词监控工具启动中...")
    print(f"访问地址: http://localhost:{Config.FLASK_PORT}")
    print("=" * 60)

    # 尝试自动初始化Reddit
    if Config.REDDIT_CLIENT_ID and Config.REDDIT_CLIENT_SECRET:
        print("正在使用环境变量中的Reddit API凭证...")
        monitor.initialize_reddit()
    else:
        print("未配置Reddit API凭证，将使用只读模式")
        monitor.initialize_reddit()

    app.run(
        host='0.0.0.0',
        port=Config.FLASK_PORT,
        debug=Config.FLASK_DEBUG
    )
