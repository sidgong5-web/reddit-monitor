"""
VOC分析报告生成器 - 生成可分享的独立HTML报告
"""
from datetime import datetime
from typing import Dict
import json

class ReportGenerator:
    """生成VOC分析HTML报告"""

    def generate_html_report(self, analysis: Dict) -> str:
        """
        生成完整的HTML报告

        Args:
            analysis: VOC分析结果

        Returns:
            HTML字符串
        """
        html = f"""<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Reddit VOC分析报告 - {analysis.get('timestamp', '')}</title>
    <style>
        {self._get_styles()}
    </style>
</head>
<body>
    <div class="report-container">
        <header class="report-header">
            <h1>🔍 Reddit VOC分析报告</h1>
            <p class="report-meta">
                生成时间: {datetime.fromisoformat(analysis.get('timestamp', datetime.now().isoformat())).strftime('%Y年%m月%d日 %H:%M:%S')}<br>
                总数据量: {analysis.get('total_items', 0)} 条
            </p>
        </header>

        {self._generate_overview_section(analysis)}
        {self._generate_sentiment_section(analysis)}
        {self._generate_keywords_section(analysis)}
        {self._generate_topics_section(analysis)}
        {self._generate_wordcloud_section(analysis)}
        {self._generate_discussion_themes_section(analysis)}
        {self._generate_keyword_comparison_section(analysis)}
        {self._generate_subreddits_section(analysis)}
        {self._generate_content_samples_section(analysis)}

        <footer class="report-footer">
            <p>📊 本报告由Reddit关键词监控工具自动生成</p>
            <p class="small-text">数据来源: Reddit RSS/JSON API</p>
        </footer>
    </div>
</body>
</html>"""
        return html

    def _get_styles(self) -> str:
        """获取CSS样式"""
        return """
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, "Helvetica Neue", Arial, sans-serif;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            padding: 20px;
            line-height: 1.6;
        }

        .report-container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            border-radius: 20px;
            box-shadow: 0 20px 60px rgba(0, 0, 0, 0.3);
            overflow: hidden;
        }

        .report-header {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 40px;
            text-align: center;
        }

        .report-header h1 {
            font-size: 2.5em;
            margin-bottom: 15px;
        }

        .report-meta {
            font-size: 1.1em;
            opacity: 0.9;
        }

        .section {
            padding: 40px;
            border-bottom: 1px solid #e0e0e0;
        }

        .section:last-of-type {
            border-bottom: none;
        }

        .section h2 {
            font-size: 1.8em;
            margin-bottom: 20px;
            color: #333;
        }

        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .stat-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            text-align: center;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }

        .stat-value {
            font-size: 2.5em;
            font-weight: bold;
            margin-bottom: 10px;
        }

        .stat-label {
            font-size: 1em;
            opacity: 0.9;
        }

        .sentiment-bars {
            margin-top: 20px;
        }

        .sentiment-item {
            margin-bottom: 20px;
        }

        .sentiment-label {
            display: inline-block;
            width: 80px;
            font-weight: bold;
            font-size: 1.1em;
        }

        .sentiment-label.positive { color: #4caf50; }
        .sentiment-label.neutral { color: #ff9800; }
        .sentiment-label.negative { color: #f44336; }

        .sentiment-bar {
            display: inline-block;
            width: calc(100% - 180px);
            height: 35px;
            background: #f0f0f0;
            border-radius: 20px;
            overflow: hidden;
            vertical-align: middle;
            margin: 0 10px;
        }

        .sentiment-fill {
            height: 100%;
            transition: width 0.5s ease;
        }

        .sentiment-fill.positive { background: linear-gradient(90deg, #4caf50, #8bc34a); }
        .sentiment-fill.neutral { background: linear-gradient(90deg, #ff9800, #ffc107); }
        .sentiment-fill.negative { background: linear-gradient(90deg, #f44336, #e91e63); }

        .sentiment-percent {
            display: inline-block;
            width: 60px;
            font-weight: bold;
            font-size: 1.1em;
        }

        .keywords-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(150px, 1fr));
            gap: 15px;
            margin-top: 20px;
        }

        .keyword-tag {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 15px;
            border-radius: 10px;
            text-align: center;
            box-shadow: 0 2px 8px rgba(102, 126, 234, 0.3);
        }

        .keyword-text {
            font-size: 1.2em;
            font-weight: bold;
            margin-bottom: 5px;
        }

        .keyword-count {
            font-size: 0.9em;
            opacity: 0.9;
        }

        .topics-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .topic-card {
            background: #f5f5f5;
            padding: 20px;
            border-radius: 10px;
            border-left: 4px solid #667eea;
        }

        .topic-name {
            font-size: 1.2em;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }

        .topic-count {
            font-size: 1.5em;
            color: #667eea;
            font-weight: bold;
        }

        .wordcloud-box {
            background: linear-gradient(135deg, #f5f7fa 0%, #c3cfe2 100%);
            padding: 40px;
            border-radius: 15px;
            min-height: 300px;
            display: flex;
            flex-wrap: wrap;
            justify-content: center;
            align-items: center;
            gap: 15px;
            margin-top: 20px;
        }

        .word-item {
            font-weight: bold;
            cursor: default;
            transition: transform 0.2s;
            padding: 5px 10px;
        }

        .word-item:hover {
            transform: scale(1.1);
        }

        .themes-list {
            margin-top: 20px;
        }

        .theme-item {
            background: #f9f9f9;
            padding: 15px 20px;
            margin-bottom: 10px;
            border-radius: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
            border-left: 4px solid #667eea;
        }

        .theme-phrase {
            font-size: 1.1em;
            font-weight: 500;
            color: #333;
        }

        .theme-count {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
        }

        .keyword-comparison-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: 20px;
            margin-top: 20px;
        }

        .keyword-comparison-card {
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            padding: 25px;
            border-radius: 15px;
            box-shadow: 0 4px 15px rgba(102, 126, 234, 0.4);
        }

        .keyword-comparison-card h3 {
            margin-bottom: 20px;
            font-size: 1.5em;
            border-bottom: 2px solid rgba(255, 255, 255, 0.3);
            padding-bottom: 10px;
        }

        .comparison-stat {
            margin-bottom: 15px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .comparison-stat-label {
            font-size: 1em;
            opacity: 0.9;
        }

        .comparison-stat-value {
            font-size: 1.3em;
            font-weight: bold;
        }

        .comparison-sentiment {
            display: flex;
            gap: 10px;
            margin-top: 10px;
        }

        .sentiment-badge {
            flex: 1;
            padding: 8px;
            border-radius: 8px;
            text-align: center;
            font-size: 0.9em;
            background: rgba(255, 255, 255, 0.2);
        }

        .comparison-samples {
            margin-top: 15px;
            padding-top: 15px;
            border-top: 1px solid rgba(255, 255, 255, 0.3);
        }

        .comparison-samples h4 {
            font-size: 1em;
            margin-bottom: 10px;
            opacity: 0.9;
        }

        .sample-title-mini {
            font-size: 0.9em;
            opacity: 0.8;
            margin-bottom: 8px;
            padding-left: 10px;
            border-left: 2px solid rgba(255, 255, 255, 0.5);
        }

        .list-container {
            margin-top: 20px;
        }

        .list-item {
            background: #f5f5f5;
            padding: 15px 20px;
            margin-bottom: 10px;
            border-radius: 8px;
            display: flex;
            justify-content: space-between;
            align-items: center;
        }

        .list-item-name {
            font-size: 1.1em;
            font-weight: 500;
            color: #333;
        }

        .list-item-count {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
        }

        .content-samples {
            margin-top: 20px;
        }

        .content-sample-card {
            background: #f9f9f9;
            border: 1px solid #e0e0e0;
            border-radius: 10px;
            padding: 20px;
            margin-bottom: 20px;
            box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
        }

        .sample-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: 15px;
            padding-bottom: 10px;
            border-bottom: 2px solid #e0e0e0;
        }

        .sample-type {
            background: #667eea;
            color: white;
            padding: 5px 15px;
            border-radius: 20px;
            font-size: 0.9em;
            font-weight: bold;
        }

        .sample-score {
            font-size: 1.3em;
            font-weight: bold;
            color: #667eea;
        }

        .sample-title {
            font-size: 1.3em;
            font-weight: bold;
            color: #333;
            margin-bottom: 10px;
        }

        .sample-content {
            color: #666;
            margin-bottom: 15px;
            line-height: 1.6;
        }

        .sample-meta {
            display: flex;
            gap: 20px;
            color: #888;
            font-size: 0.9em;
            flex-wrap: wrap;
        }

        .sample-meta-item {
            display: flex;
            align-items: center;
            gap: 5px;
        }

        .sample-link {
            color: #667eea;
            text-decoration: none;
            font-weight: 500;
        }

        .sample-link:hover {
            text-decoration: underline;
        }

        .report-footer {
            background: #f5f5f5;
            padding: 30px;
            text-align: center;
            color: #666;
        }

        .report-footer p {
            margin-bottom: 10px;
        }

        .small-text {
            font-size: 0.9em;
            opacity: 0.8;
        }

        .empty-state {
            text-align: center;
            padding: 40px;
            color: #999;
            font-style: italic;
        }
        """

    def _generate_overview_section(self, analysis: Dict) -> str:
        """生成概览部分"""
        stats = analysis.get('statistics', {})
        return f"""
        <section class="section">
            <h2>📊 数据概览</h2>
            <div class="stats-grid">
                <div class="stat-card">
                    <div class="stat-value">{analysis.get('total_items', 0)}</div>
                    <div class="stat-label">总数据量</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{stats.get('average_score', 0)}</div>
                    <div class="stat-label">平均得分</div>
                </div>
                <div class="stat-card">
                    <div class="stat-value">{stats.get('average_comments', 0)}</div>
                    <div class="stat-label">平均评论数</div>
                </div>
            </div>
        </section>
        """

    def _generate_sentiment_section(self, analysis: Dict) -> str:
        """生成情感分析部分"""
        sentiment = analysis.get('sentiment', {})
        positive = sentiment.get('positive', {})
        neutral = sentiment.get('neutral', {})
        negative = sentiment.get('negative', {})

        return f"""
        <section class="section">
            <h2>😊 情感分析</h2>
            <div class="sentiment-bars">
                <div class="sentiment-item">
                    <span class="sentiment-label positive">正面</span>
                    <div class="sentiment-bar">
                        <div class="sentiment-fill positive" style="width: {positive.get('percentage', 0)}%"></div>
                    </div>
                    <span class="sentiment-percent">{positive.get('percentage', 0)}%</span>
                </div>
                <div class="sentiment-item">
                    <span class="sentiment-label neutral">中性</span>
                    <div class="sentiment-bar">
                        <div class="sentiment-fill neutral" style="width: {neutral.get('percentage', 0)}%"></div>
                    </div>
                    <span class="sentiment-percent">{neutral.get('percentage', 0)}%</span>
                </div>
                <div class="sentiment-item">
                    <span class="sentiment-label negative">负面</span>
                    <div class="sentiment-bar">
                        <div class="sentiment-fill negative" style="width: {negative.get('percentage', 0)}%"></div>
                    </div>
                    <span class="sentiment-percent">{negative.get('percentage', 0)}%</span>
                </div>
            </div>
        </section>
        """

    def _generate_keywords_section(self, analysis: Dict) -> str:
        """生成关键词部分"""
        keywords = analysis.get('keywords', [])[:10]

        if not keywords:
            return '<section class="section"><h2>🔤 Top 10 关键词</h2><div class="empty-state">暂无关键词数据</div></section>'

        keywords_html = ''.join([
            f'<div class="keyword-tag"><div class="keyword-text">{kw["word"]}</div><div class="keyword-count">{kw["count"]}次</div></div>'
            for kw in keywords
        ])

        return f"""
        <section class="section">
            <h2>🔤 Top 10 关键词</h2>
            <div class="keywords-grid">
                {keywords_html}
            </div>
        </section>
        """

    def _generate_topics_section(self, analysis: Dict) -> str:
        """生成主题分类部分"""
        topics = analysis.get('topics', {})

        if not topics:
            return '<section class="section"><h2>🏷️ 主题分类</h2><div class="empty-state">暂无主题数据</div></section>'

        topics_html = ''.join([
            f'<div class="topic-card"><div class="topic-name">{name}</div><div class="topic-count">{count}</div></div>'
            for name, count in topics.items()
        ])

        return f"""
        <section class="section">
            <h2>🏷️ 主题分类</h2>
            <div class="topics-grid">
                {topics_html}
            </div>
        </section>
        """

    def _generate_wordcloud_section(self, analysis: Dict) -> str:
        """生成词云部分"""
        wordcloud_data = analysis.get('wordcloud_data', [])[:50]

        if not wordcloud_data:
            return '<section class="section"><h2>☁️ 词云</h2><div class="empty-state">暂无词云数据</div></section>'

        import random
        words_html = ''.join([
            f'<span class="word-item" style="font-size: {min(12 + word["weight"] / 5, 40)}px; color: hsl({random.randint(0, 360)}, 70%, 50%)">{word["text"]}</span>'
            for word in wordcloud_data
        ])

        return f"""
        <section class="section">
            <h2>☁️ 词云</h2>
            <div class="wordcloud-box">
                {words_html}
            </div>
        </section>
        """

    def _generate_discussion_themes_section(self, analysis: Dict) -> str:
        """生成讨论主题部分"""
        themes = analysis.get('discussion_themes', [])

        if not themes:
            return '<section class="section"><h2>💬 大家在讨论什么</h2><div class="empty-state">暂无讨论主题数据</div></section>'

        themes_html = ''.join([
            f'<div class="theme-item"><span class="theme-phrase">"{theme["phrase"]}"</span><span class="theme-count">{theme["count"]}次</span></div>'
            for theme in themes
        ])

        return f"""
        <section class="section">
            <h2>💬 大家在讨论什么</h2>
            <p class="small-text" style="margin-bottom: 15px; color: #666;">基于高频词组分析，展示主要讨论的话题</p>
            <div class="themes-list">
                {themes_html}
            </div>
        </section>
        """

    def _generate_keyword_comparison_section(self, analysis: Dict) -> str:
        """生成关键词对比部分"""
        keyword_breakdown = analysis.get('keyword_breakdown', {})

        if not keyword_breakdown:
            return '<section class="section"><h2>⚖️ 关键词对比分析</h2><div class="empty-state">暂无对比数据</div></section>'

        cards_html = ''
        for keyword, data in keyword_breakdown.items():
            samples_html = ''.join([
                f'<div class="sample-title-mini">{title}</div>'
                for title in data.get('sample_titles', [])[:3]
            ])

            subreddits_html = '、'.join([
                f"r/{sub['name']}"
                for sub in data.get('top_subreddits', [])[:3]
            ])

            cards_html += f"""
            <div class="keyword-comparison-card">
                <h3>关键词: {keyword}</h3>
                <div class="comparison-stat">
                    <span class="comparison-stat-label">数据量:</span>
                    <span class="comparison-stat-value">{data.get('count', 0)}</span>
                </div>
                <div class="comparison-stat">
                    <span class="comparison-stat-label">平均得分:</span>
                    <span class="comparison-stat-value">{data.get('avg_score', 0)}</span>
                </div>
                <div class="comparison-stat">
                    <span class="comparison-stat-label">平均评论:</span>
                    <span class="comparison-stat-value">{data.get('avg_comments', 0)}</span>
                </div>
                <div class="comparison-sentiment">
                    <div class="sentiment-badge">
                        <div>😊 正面</div>
                        <div style="font-size: 1.2em; font-weight: bold;">{data.get('positive', 0)}</div>
                    </div>
                    <div class="sentiment-badge">
                        <div>😐 中性</div>
                        <div style="font-size: 1.2em; font-weight: bold;">{data.get('neutral', 0)}</div>
                    </div>
                    <div class="sentiment-badge">
                        <div>😞 负面</div>
                        <div style="font-size: 1.2em; font-weight: bold;">{data.get('negative', 0)}</div>
                    </div>
                </div>
                <div class="comparison-stat" style="margin-top: 15px;">
                    <span class="comparison-stat-label">Top Subreddit:</span>
                    <span class="comparison-stat-value" style="font-size: 0.9em;">{subreddits_html}</span>
                </div>
                <div class="comparison-samples">
                    <h4>样例标题:</h4>
                    {samples_html}
                </div>
            </div>
            """

        return f"""
        <section class="section">
            <h2>⚖️ 关键词对比分析</h2>
            <div class="keyword-comparison-grid">
                {cards_html}
            </div>
        </section>
        """

    def _generate_subreddits_section(self, analysis: Dict) -> str:
        """生成Top Subreddits部分"""
        stats = analysis.get('statistics', {})
        subreddits = stats.get('top_subreddits', [])

        if not subreddits:
            return '<section class="section"><h2>📍 Top Subreddits</h2><div class="empty-state">暂无Subreddit数据</div></section>'

        subreddits_html = ''.join([
            f'<div class="list-item"><span class="list-item-name">r/{sub["name"]}</span><span class="list-item-count">{sub["count"]}</span></div>'
            for sub in subreddits
        ])

        return f"""
        <section class="section">
            <h2>📍 Top Subreddits</h2>
            <div class="list-container">
                {subreddits_html}
            </div>
        </section>
        """

    def _generate_content_samples_section(self, analysis: Dict) -> str:
        """生成内容样例部分"""
        samples = analysis.get('content_samples', [])

        if not samples:
            return '<section class="section"><h2>📄 热门内容</h2><div class="empty-state">暂无内容样例</div></section>'

        samples_html = ''
        for sample in samples:
            content_text = sample.get('content', sample.get('title', ''))[:300]
            samples_html += f"""
            <div class="content-sample-card">
                <div class="sample-header">
                    <span class="sample-type">{sample.get('type', 'post')}</span>
                    <span class="sample-score">⬆ {sample.get('score', 0)}</span>
                </div>
                <div class="sample-title">{sample.get('title', '无标题')}</div>
                <div class="sample-content">{content_text}{'...' if len(content_text) >= 300 else ''}</div>
                <div class="sample-meta">
                    <div class="sample-meta-item">👤 {sample.get('author', 'unknown')}</div>
                    <div class="sample-meta-item">📍 r/{sample.get('subreddit', 'unknown')}</div>
                    <div class="sample-meta-item">🏷️ {sample.get('keyword', '')}</div>
                    <div class="sample-meta-item">
                        <a href="{sample.get('url', '#')}" target="_blank" class="sample-link">查看原帖 →</a>
                    </div>
                </div>
            </div>
            """

        return f"""
        <section class="section">
            <h2>📄 热门内容</h2>
            <p class="small-text" style="margin-bottom: 15px; color: #666;">Top 10 高得分帖子/评论</p>
            <div class="content-samples">
                {samples_html}
            </div>
        </section>
        """
