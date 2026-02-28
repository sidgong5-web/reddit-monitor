import praw
import json
import os
from datetime import datetime
from typing import List, Dict, Set
from config import Config

class RedditMonitor:
    def __init__(self):
        """初始化Reddit监控器"""
        self.reddit = None
        self.seen_ids: Set[str] = set()
        self.load_seen_ids()

    def initialize_reddit(self, client_id: str = None, client_secret: str = None):
        """初始化Reddit API连接"""
        client_id = client_id or Config.REDDIT_CLIENT_ID
        client_secret = client_secret or Config.REDDIT_CLIENT_SECRET

        if not client_id or not client_secret:
            # 使用只读模式
            self.reddit = praw.Reddit(
                client_id='_',
                client_secret='_',
                user_agent=Config.REDDIT_USER_AGENT
            )
        else:
            self.reddit = praw.Reddit(
                client_id=client_id,
                client_secret=client_secret,
                user_agent=Config.REDDIT_USER_AGENT
            )

        return self.reddit is not None

    def load_seen_ids(self):
        """加载已见过的帖子ID"""
        seen_file = os.path.join(Config.DATA_DIR, 'seen_ids.json')
        if os.path.exists(seen_file):
            try:
                with open(seen_file, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                    self.seen_ids = set(data.get('ids', []))
            except Exception as e:
                print(f"加载seen_ids失败: {e}")

    def save_seen_ids(self):
        """保存已见过的帖子ID"""
        seen_file = os.path.join(Config.DATA_DIR, 'seen_ids.json')
        try:
            # 只保留最近10000个ID，避免文件过大
            ids_list = list(self.seen_ids)[-10000:]
            with open(seen_file, 'w', encoding='utf-8') as f:
                json.dump({'ids': ids_list}, f)
            self.seen_ids = set(ids_list)
        except Exception as e:
            print(f"保存seen_ids失败: {e}")

    def search_keywords(
        self,
        keywords: List[str],
        subreddits: List[str] = None,
        search_posts: bool = True,
        search_comments: bool = True,
        limit: int = 100
    ) -> List[Dict]:
        """
        搜索关键词

        Args:
            keywords: 关键词列表
            subreddits: subreddit列表，None表示全站搜索
            search_posts: 是否搜索帖子
            search_comments: 是否搜索评论
            limit: 每次搜索的结果数量限制

        Returns:
            匹配结果列表
        """
        if not self.reddit:
            raise Exception("Reddit API未初始化")

        results = []

        for keyword in keywords:
            if not keyword.strip():
                continue

            # 搜索帖子
            if search_posts:
                results.extend(self._search_posts(keyword, subreddits, limit))

            # 搜索评论
            if search_comments:
                results.extend(self._search_comments(keyword, subreddits, limit))

        # 保存已见ID
        self.save_seen_ids()

        return results

    def _search_posts(self, keyword: str, subreddits: List[str], limit: int) -> List[Dict]:
        """搜索帖子"""
        results = []

        try:
            if subreddits:
                # 搜索特定subreddits
                for subreddit_name in subreddits:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    for post in subreddit.search(keyword, limit=limit, sort='new'):
                        if post.id not in self.seen_ids:
                            results.append(self._format_post(post, keyword))
                            self.seen_ids.add(post.id)
            else:
                # 全站搜索
                for post in self.reddit.subreddit('all').search(keyword, limit=limit, sort='new'):
                    if post.id not in self.seen_ids:
                        results.append(self._format_post(post, keyword))
                        self.seen_ids.add(post.id)
        except Exception as e:
            print(f"搜索帖子时出错 (关键词: {keyword}): {e}")

        return results

    def _search_comments(self, keyword: str, subreddits: List[str], limit: int) -> List[Dict]:
        """搜索评论"""
        results = []

        try:
            if subreddits:
                # 搜索特定subreddits的评论
                for subreddit_name in subreddits:
                    subreddit = self.reddit.subreddit(subreddit_name)
                    for comment in subreddit.comments(limit=limit):
                        if keyword.lower() in comment.body.lower() and comment.id not in self.seen_ids:
                            results.append(self._format_comment(comment, keyword))
                            self.seen_ids.add(comment.id)
            else:
                # 全站评论搜索（获取最新评论）
                for comment in self.reddit.subreddit('all').comments(limit=limit):
                    if keyword.lower() in comment.body.lower() and comment.id not in self.seen_ids:
                        results.append(self._format_comment(comment, keyword))
                        self.seen_ids.add(comment.id)
        except Exception as e:
            print(f"搜索评论时出错 (关键词: {keyword}): {e}")

        return results

    def _format_post(self, post, keyword: str) -> Dict:
        """格式化帖子数据"""
        return {
            'type': 'post',
            'id': post.id,
            'keyword': keyword,
            'title': post.title,
            'content': post.selftext[:500] if post.selftext else '',
            'author': str(post.author) if post.author else '[deleted]',
            'subreddit': str(post.subreddit),
            'url': f"https://reddit.com{post.permalink}",
            'score': post.score,
            'num_comments': post.num_comments,
            'created_utc': datetime.fromtimestamp(post.created_utc).isoformat(),
            'timestamp': datetime.now().isoformat()
        }

    def _format_comment(self, comment, keyword: str) -> Dict:
        """格式化评论数据"""
        return {
            'type': 'comment',
            'id': comment.id,
            'keyword': keyword,
            'content': comment.body[:500],
            'author': str(comment.author) if comment.author else '[deleted]',
            'subreddit': str(comment.subreddit),
            'url': f"https://reddit.com{comment.permalink}",
            'score': comment.score,
            'post_title': comment.submission.title if hasattr(comment, 'submission') else '',
            'created_utc': datetime.fromtimestamp(comment.created_utc).isoformat(),
            'timestamp': datetime.now().isoformat()
        }

    def monitor_subreddit_new(self, subreddit_name: str, keywords: List[str], limit: int = 10) -> List[Dict]:
        """监控subreddit的最新帖子"""
        results = []

        try:
            subreddit = self.reddit.subreddit(subreddit_name)
            for post in subreddit.new(limit=limit):
                if post.id in self.seen_ids:
                    continue

                # 检查关键词
                for keyword in keywords:
                    if (keyword.lower() in post.title.lower() or
                        keyword.lower() in post.selftext.lower()):
                        results.append(self._format_post(post, keyword))
                        self.seen_ids.add(post.id)
                        break
        except Exception as e:
            print(f"监控subreddit出错 ({subreddit_name}): {e}")

        self.save_seen_ids()
        return results
