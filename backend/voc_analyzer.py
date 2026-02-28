import re
from collections import Counter
from typing import List, Dict
from datetime import datetime

class VOCAnalyzer:
    """VOC (Voice of Customer) 分析器"""

    def __init__(self):
        # 情感词典（简单版本，可扩展）
        self.positive_words = {
            'good', 'great', 'awesome', 'excellent', 'amazing', 'love', 'best',
            'perfect', 'wonderful', 'fantastic', 'like', 'helpful', 'nice',
            'better', 'incredible', 'outstanding', 'brilliant', 'superb'
        }
        self.negative_words = {
            'bad', 'terrible', 'awful', 'horrible', 'hate', 'worst', 'poor',
            'disappointing', 'useless', 'broken', 'problem', 'issue', 'bug',
            'sucks', 'annoying', 'frustrating', 'disappointed', 'worse'
        }

        # 停用词
        self.stop_words = {
            'the', 'a', 'an', 'and', 'or', 'but', 'in', 'on', 'at', 'to', 'for',
            'of', 'with', 'by', 'from', 'as', 'is', 'was', 'are', 'were', 'be',
            'been', 'being', 'have', 'has', 'had', 'do', 'does', 'did', 'will',
            'would', 'could', 'should', 'may', 'might', 'must', 'can', 'this',
            'that', 'these', 'those', 'i', 'you', 'he', 'she', 'it', 'we', 'they',
            'my', 'your', 'his', 'her', 'its', 'our', 'their', 'me', 'him', 'them',
            'what', 'which', 'who', 'when', 'where', 'why', 'how', 'not', 'just'
        }

    def analyze(self, results: List[Dict]) -> Dict:
        """
        对搜索结果进行VOC分析

        Args:
            results: 搜索结果列表

        Returns:
            分析结果字典
        """
        if not results:
            return self._empty_analysis()

        # 收集所有文本
        all_text = []
        for item in results:
            all_text.append(item.get('title', ''))
            all_text.append(item.get('content', ''))

        combined_text = ' '.join(all_text)

        # 执行各项分析
        sentiment = self._analyze_sentiment(results)
        keywords = self._extract_keywords(combined_text)
        word_freq = self._calculate_word_frequency(combined_text)
        topics = self._classify_topics(results)
        trends = self._analyze_trends(results)
        stats = self._calculate_statistics(results)

        # 新增功能
        wordcloud_data = self._generate_wordcloud_data(combined_text, top_n=50)
        content_samples = self._get_content_samples(results, limit=10)
        discussion_themes = self._extract_discussion_themes(results)
        keyword_breakdown = self._analyze_by_keyword(results)

        return {
            'total_items': len(results),
            'sentiment': sentiment,
            'keywords': keywords,
            'word_frequency': word_freq,
            'topics': topics,
            'trends': trends,
            'statistics': stats,
            'wordcloud_data': wordcloud_data,
            'content_samples': content_samples,
            'discussion_themes': discussion_themes,
            'keyword_breakdown': keyword_breakdown,
            'timestamp': datetime.now().isoformat()
        }

    def _analyze_sentiment(self, results: List[Dict]) -> Dict:
        """情感分析"""
        positive_count = 0
        negative_count = 0
        neutral_count = 0

        for item in results:
            text = (item.get('title', '') + ' ' + item.get('content', '')).lower()
            words = re.findall(r'\b\w+\b', text)

            pos_score = sum(1 for word in words if word in self.positive_words)
            neg_score = sum(1 for word in words if word in self.negative_words)

            if pos_score > neg_score:
                positive_count += 1
            elif neg_score > pos_score:
                negative_count += 1
            else:
                neutral_count += 1

        total = len(results)
        return {
            'positive': {
                'count': positive_count,
                'percentage': round(positive_count / total * 100, 1) if total > 0 else 0
            },
            'negative': {
                'count': negative_count,
                'percentage': round(negative_count / total * 100, 1) if total > 0 else 0
            },
            'neutral': {
                'count': neutral_count,
                'percentage': round(neutral_count / total * 100, 1) if total > 0 else 0
            }
        }

    def _extract_keywords(self, text: str, top_n: int = 10) -> List[Dict]:
        """提取关键词"""
        words = re.findall(r'\b\w+\b', text.lower())

        # 过滤停用词和短词
        filtered_words = [
            word for word in words
            if word not in self.stop_words and len(word) > 3
        ]

        # 统计词频
        word_counts = Counter(filtered_words)

        # 返回Top N关键词
        top_keywords = word_counts.most_common(top_n)
        return [{'word': word, 'count': count} for word, count in top_keywords]

    def _calculate_word_frequency(self, text: str, top_n: int = 20) -> List[Dict]:
        """计算词频"""
        words = re.findall(r'\b\w+\b', text.lower())
        filtered_words = [word for word in words if word not in self.stop_words]

        word_counts = Counter(filtered_words)
        top_words = word_counts.most_common(top_n)

        return [{'word': word, 'frequency': count} for word, count in top_words]

    def _classify_topics(self, results: List[Dict]) -> Dict:
        """主题分类"""
        # 技术相关关键词
        tech_keywords = {'python', 'java', 'javascript', 'code', 'programming',
                        'software', 'api', 'bug', 'feature', 'app', 'web'}

        # 问题相关关键词
        question_keywords = {'how', 'what', 'why', 'when', 'where', 'help',
                           'question', 'ask', 'problem'}

        # 讨论相关关键词
        discussion_keywords = {'think', 'opinion', 'discuss', 'debate', 'views',
                             'thoughts', 'ideas'}

        tech_count = 0
        question_count = 0
        discussion_count = 0
        other_count = 0

        for item in results:
            text = (item.get('title', '') + ' ' + item.get('content', '')).lower()
            words = set(re.findall(r'\b\w+\b', text))

            is_tech = bool(words & tech_keywords)
            is_question = bool(words & question_keywords)
            is_discussion = bool(words & discussion_keywords)

            if is_tech:
                tech_count += 1
            elif is_question:
                question_count += 1
            elif is_discussion:
                discussion_count += 1
            else:
                other_count += 1

        return {
            '技术相关': tech_count,
            '问题求助': question_count,
            '讨论交流': discussion_count,
            '其他': other_count
        }

    def _analyze_trends(self, results: List[Dict]) -> Dict:
        """趋势分析（按时间）"""
        if not results:
            return {'daily': {}, 'hourly': {}}

        # 按日期统计
        daily_counts = Counter()
        hourly_counts = Counter()

        for item in results:
            created = item.get('created_utc', '')
            if created:
                try:
                    dt = datetime.fromisoformat(created.replace('Z', '+00:00'))
                    date_str = dt.strftime('%Y-%m-%d')
                    hour_str = dt.strftime('%H:00')

                    daily_counts[date_str] += 1
                    hourly_counts[hour_str] += 1
                except:
                    pass

        return {
            'daily': dict(sorted(daily_counts.items())),
            'hourly': dict(sorted(hourly_counts.items()))
        }

    def _calculate_statistics(self, results: List[Dict]) -> Dict:
        """计算统计数据"""
        if not results:
            return {}

        scores = [item.get('score', 0) for item in results]
        comments = [item.get('num_comments', 0) for item in results]

        # 按subreddit统计
        subreddit_counts = Counter()
        for item in results:
            subreddit_counts[item.get('subreddit', 'unknown')] += 1

        # 按作者统计
        author_counts = Counter()
        for item in results:
            author = item.get('author', '[deleted]')
            if author != '[deleted]':
                author_counts[author] += 1

        return {
            'average_score': round(sum(scores) / len(scores), 1) if scores else 0,
            'max_score': max(scores) if scores else 0,
            'min_score': min(scores) if scores else 0,
            'average_comments': round(sum(comments) / len(comments), 1) if comments else 0,
            'top_subreddits': [
                {'name': name, 'count': count}
                for name, count in subreddit_counts.most_common(5)
            ],
            'top_authors': [
                {'name': name, 'count': count}
                for name, count in author_counts.most_common(5)
            ]
        }

    def _empty_analysis(self) -> Dict:
        """返回空分析结果"""
        return {
            'total_items': 0,
            'sentiment': {
                'positive': {'count': 0, 'percentage': 0},
                'negative': {'count': 0, 'percentage': 0},
                'neutral': {'count': 0, 'percentage': 0}
            },
            'keywords': [],
            'word_frequency': [],
            'topics': {},
            'trends': {'daily': {}, 'hourly': {}},
            'statistics': {},
            'wordcloud_data': [],
            'content_samples': [],
            'discussion_themes': [],
            'keyword_breakdown': {},
            'timestamp': datetime.now().isoformat()
        }

    def _generate_wordcloud_data(self, text: str, top_n: int = 50) -> List[Dict]:
        """生成词云数据"""
        words = re.findall(r'\b\w+\b', text.lower())
        filtered_words = [word for word in words if word not in self.stop_words and len(word) > 2]

        word_counts = Counter(filtered_words)
        top_words = word_counts.most_common(top_n)

        # 返回适合词云渲染的格式
        max_count = top_words[0][1] if top_words else 1
        return [
            {
                'text': word,
                'size': count,
                'weight': round(count / max_count * 100, 2)
            }
            for word, count in top_words
        ]

    def _get_content_samples(self, results: List[Dict], limit: int = 10) -> List[Dict]:
        """获取内容样例（高得分的帖子/评论）"""
        # 按得分排序
        sorted_results = sorted(results, key=lambda x: x.get('score', 0), reverse=True)

        samples = []
        for item in sorted_results[:limit]:
            samples.append({
                'type': item.get('type', 'post'),
                'title': item.get('title', ''),
                'content': item.get('content', '')[:300],  # 限制长度
                'author': item.get('author', ''),
                'subreddit': item.get('subreddit', ''),
                'score': item.get('score', 0),
                'url': item.get('url', ''),
                'keyword': item.get('keyword', '')
            })

        return samples

    def _extract_discussion_themes(self, results: List[Dict]) -> List[Dict]:
        """提取讨论主题 - 分析大家在讨论什么"""
        # 提取所有文本的2-3词组合（n-grams）
        all_text = []
        for item in results:
            text = (item.get('title', '') + ' ' + item.get('content', '')).lower()
            all_text.append(text)

        combined = ' '.join(all_text)
        words = re.findall(r'\b\w+\b', combined)

        # 生成2词组合和3词组合
        bigrams = []
        trigrams = []

        for i in range(len(words) - 1):
            if words[i] not in self.stop_words and words[i+1] not in self.stop_words:
                bigram = f"{words[i]} {words[i+1]}"
                bigrams.append(bigram)

        for i in range(len(words) - 2):
            if (words[i] not in self.stop_words and
                words[i+1] not in self.stop_words and
                words[i+2] not in self.stop_words):
                trigram = f"{words[i]} {words[i+1]} {words[i+2]}"
                trigrams.append(trigram)

        # 统计频率
        bigram_counts = Counter(bigrams)
        trigram_counts = Counter(trigrams)

        themes = []

        # Top 5 三词组合
        for phrase, count in trigram_counts.most_common(5):
            if count >= 2:  # 至少出现2次
                themes.append({
                    'phrase': phrase,
                    'count': count,
                    'type': '3-word'
                })

        # Top 10 两词组合
        for phrase, count in bigram_counts.most_common(10):
            if count >= 3:  # 至少出现3次
                themes.append({
                    'phrase': phrase,
                    'count': count,
                    'type': '2-word'
                })

        return themes[:15]  # 返回Top 15

    def _analyze_by_keyword(self, results: List[Dict]) -> Dict:
        """按关键词分组分析 - 用于关键词对比"""
        keyword_data = {}

        for item in results:
            keyword = item.get('keyword', 'unknown')

            if keyword not in keyword_data:
                keyword_data[keyword] = {
                    'keyword': keyword,
                    'count': 0,
                    'total_score': 0,
                    'total_comments': 0,
                    'positive': 0,
                    'negative': 0,
                    'neutral': 0,
                    'subreddits': Counter(),
                    'sample_titles': []
                }

            data = keyword_data[keyword]
            data['count'] += 1
            data['total_score'] += item.get('score', 0)
            data['total_comments'] += item.get('num_comments', 0)

            # 情感分析
            text = (item.get('title', '') + ' ' + item.get('content', '')).lower()
            words = re.findall(r'\b\w+\b', text)

            pos_score = sum(1 for word in words if word in self.positive_words)
            neg_score = sum(1 for word in words if word in self.negative_words)

            if pos_score > neg_score:
                data['positive'] += 1
            elif neg_score > pos_score:
                data['negative'] += 1
            else:
                data['neutral'] += 1

            # 统计subreddit
            data['subreddits'][item.get('subreddit', 'unknown')] += 1

            # 保存样例标题
            if len(data['sample_titles']) < 5:
                data['sample_titles'].append(item.get('title', '')[:100])

        # 计算平均值并格式化
        for keyword, data in keyword_data.items():
            count = data['count']
            data['avg_score'] = round(data['total_score'] / count, 1) if count > 0 else 0
            data['avg_comments'] = round(data['total_comments'] / count, 1) if count > 0 else 0
            data['top_subreddits'] = [
                {'name': name, 'count': cnt}
                for name, cnt in data['subreddits'].most_common(3)
            ]
            del data['total_score']
            del data['total_comments']
            del data['subreddits']

        return keyword_data
