import requests
import json
import time
from datetime import datetime
from typing import List, Dict, Set
from config import Config

class RedditRSS:
    """使用Reddit的公开JSON接口抓取数据，无需API凭证"""

    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': Config.REDDIT_USER_AGENT
        })
        self.seen_ids: Set[str] = set()
        self.last_request_time = 0
        self.request_delay = 2  # 每次请求间隔2秒，避免被限制

    def _rate_limit(self):
        """简单的速率限制"""
        current_time = time.time()
        time_since_last = current_time - self.last_request_time
        if time_since_last < self.request_delay:
            time.sleep(self.request_delay - time_since_last)
        self.last_request_time = time.time()

    def _fetch_json(self, url: str, params: dict = None) -> dict:
        """获取Reddit的JSON数据"""
        self._rate_limit()

        try:
            response = self.session.get(url, params=params, timeout=10)
            response.raise_for_status()
            return response.json()
        except Exception as e:
            print(f"获取数据失败 ({url}): {e}")
            return {}

    def search_subreddit(self, subreddit: str, keywords: List[str], limit: int = 25) -> List[Dict]:
        """搜索特定subreddit的新帖子"""
        results = []

        # 获取subreddit的最新帖子
        url = f"https://www.reddit.com/r/{subreddit}/new.json"
        data = self._fetch_json(url, params={'limit': limit})

        if not data or 'data' not in data:
            return results

        posts = data['data'].get('children', [])

        for post_data in posts:
            post = post_data.get('data', {})
            post_id = post.get('id', '')

            if post_id in self.seen_ids:
                continue

            # 检查是否包含关键词
            title = post.get('title', '').lower()
            selftext = post.get('selftext', '').lower()

            for keyword in keywords:
                keyword_lower = keyword.lower()
                if keyword_lower in title or keyword_lower in selftext:
                    results.append(self._format_post(post, keyword))
                    self.seen_ids.add(post_id)
                    break

        return results

    def search_all(self, keywords: List[str], limit: int = 25) -> List[Dict]:
        """在全站搜索关键词"""
        results = []

        for keyword in keywords:
            url = "https://www.reddit.com/search.json"
            params = {
                'q': keyword,
                'sort': 'new',
                'limit': limit,
                't': 'day'  # 只搜索最近一天的
            }

            data = self._fetch_json(url, params=params)

            if not data or 'data' not in data:
                continue

            posts = data['data'].get('children', [])

            for post_data in posts:
                post = post_data.get('data', {})
                post_id = post.get('id', '')

                if post_id not in self.seen_ids:
                    results.append(self._format_post(post, keyword))
                    self.seen_ids.add(post_id)

        return results

    def _format_post(self, post: dict, keyword: str) -> Dict:
        """格式化帖子数据"""
        return {
            'type': 'post',
            'id': post.get('id', ''),
            'keyword': keyword,
            'title': post.get('title', ''),
            'content': post.get('selftext', '')[:500],
            'author': post.get('author', '[deleted]'),
            'subreddit': post.get('subreddit', ''),
            'url': f"https://reddit.com{post.get('permalink', '')}",
            'score': post.get('score', 0),
            'num_comments': post.get('num_comments', 0),
            'created_utc': datetime.fromtimestamp(post.get('created_utc', 0)).isoformat(),
            'timestamp': datetime.now().isoformat()
        }

    def get_subreddit_posts(self, subreddit: str, limit: int = 25) -> List[Dict]:
        """获取subreddit的最新帖子"""
        url = f"https://www.reddit.com/r/{subreddit}/new.json"
        data = self._fetch_json(url, params={'limit': limit})

        if not data or 'data' not in data:
            return []

        results = []
        posts = data['data'].get('children', [])

        for post_data in posts:
            post = post_data.get('data', {})
            post_id = post.get('id', '')

            if post_id not in self.seen_ids:
                results.append(self._format_post(post, ''))
                self.seen_ids.add(post_id)

        return results
