const API_BASE = 'http://localhost:5000/api';

// 页面加载时初始化
document.addEventListener('DOMContentLoaded', function() {
    initTabs();
    loadStatus();
    loadConfig();
    loadResults();

    // 定期刷新状态
    setInterval(loadStatus, 5000);
});

// 标签页切换
function initTabs() {
    const tabBtns = document.querySelectorAll('.tab-btn');
    const tabContents = document.querySelectorAll('.tab-content');

    tabBtns.forEach(btn => {
        btn.addEventListener('click', () => {
            const targetTab = btn.getAttribute('data-tab');

            tabBtns.forEach(b => b.classList.remove('active'));
            tabContents.forEach(c => c.classList.remove('active'));

            btn.classList.add('active');
            document.getElementById(`${targetTab}-tab`).classList.add('active');

            // 切换到结果页时刷新
            if (targetTab === 'results') {
                loadResults();
            }
        });
    });
}

// 加载状态
async function loadStatus() {
    try {
        const response = await fetch(`${API_BASE}/status`);
        const data = await response.json();

        document.getElementById('reddit-status').textContent =
            data.reddit_connected ? '已连接' : '未连接';
        document.getElementById('reddit-status').style.background =
            data.reddit_connected ? '#48bb78' : '#f56565';

        document.getElementById('monitor-status').textContent =
            data.active ? '运行中' : '已停止';
        document.getElementById('monitor-status').style.background =
            data.active ? '#48bb78' : '#718096';

        document.getElementById('email-status').textContent =
            data.email_enabled ? '已启用' : '未启用';
        document.getElementById('email-status').style.background =
            data.email_enabled ? '#48bb78' : '#718096';
    } catch (error) {
        console.error('加载状态失败:', error);
    }
}

// 加载配置
async function loadConfig() {
    try {
        const response = await fetch(`${API_BASE}/config`);
        const config = await response.json();

        document.getElementById('keywords').value = config.keywords?.join('\n') || '';
        document.getElementById('subreddits').value = config.subreddits?.join('\n') || '';
        document.getElementById('search-posts').checked = config.search_posts !== false;
        document.getElementById('search-comments').checked = config.search_comments !== false;
        document.getElementById('check-interval').value = config.check_interval || 60;
    } catch (error) {
        console.error('加载配置失败:', error);
    }
}

// 初始化Reddit连接
async function initReddit() {
    const clientId = document.getElementById('client-id').value.trim();
    const clientSecret = document.getElementById('client-secret').value.trim();

    try {
        const response = await fetch(`${API_BASE}/reddit/init`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                client_id: clientId,
                client_secret: clientSecret
            })
        });

        const data = await response.json();

        if (data.success) {
            showToast(data.message, 'success');
            loadStatus();
        } else {
            showToast(data.message, 'error');
        }
    } catch (error) {
        showToast('连接失败: ' + error.message, 'error');
    }
}

// 保存配置
async function saveConfig() {
    const keywords = document.getElementById('keywords').value
        .split('\n')
        .map(k => k.trim())
        .filter(k => k);

    const subreddits = document.getElementById('subreddits').value
        .split('\n')
        .map(s => s.trim())
        .filter(s => s);

    const config = {
        keywords: keywords,
        subreddits: subreddits,
        search_posts: document.getElementById('search-posts').checked,
        search_comments: document.getElementById('search-comments').checked,
        check_interval: parseInt(document.getElementById('check-interval').value)
    };

    try {
        const response = await fetch(`${API_BASE}/config`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(config)
        });

        const data = await response.json();

        if (data.success) {
            showToast('配置已保存', 'success');
        } else {
            showToast('保存失败: ' + data.message, 'error');
        }
    } catch (error) {
        showToast('保存失败: ' + error.message, 'error');
    }
}

// 启动监控
async function startMonitoring() {
    try {
        const response = await fetch(`${API_BASE}/monitor/start`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('监控已启动', 'success');
            loadStatus();
            showInfo('监控正在运行中，将自动检查新内容...');
        } else {
            showToast('启动失败: ' + data.message, 'error');
        }
    } catch (error) {
        showToast('启动失败: ' + error.message, 'error');
    }
}

// 停止监控
async function stopMonitoring() {
    try {
        const response = await fetch(`${API_BASE}/monitor/stop`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('监控已停止', 'success');
            loadStatus();
            hideInfo();
        } else {
            showToast('停止失败: ' + data.message, 'error');
        }
    } catch (error) {
        showToast('停止失败: ' + error.message, 'error');
    }
}

// 手动搜索
async function manualSearch() {
    const keywords = document.getElementById('keywords').value
        .split('\n')
        .map(k => k.trim())
        .filter(k => k);

    if (keywords.length === 0) {
        showToast('请先配置关键词', 'error');
        return;
    }

    const subreddits = document.getElementById('subreddits').value
        .split('\n')
        .map(s => s.trim())
        .filter(s => s);

    showInfo('正在搜索，请稍候...');

    try {
        const response = await fetch(`${API_BASE}/search`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                keywords: keywords,
                subreddits: subreddits,
                search_posts: document.getElementById('search-posts').checked,
                search_comments: document.getElementById('search-comments').checked,
                limit: 100
            })
        });

        const data = await response.json();

        if (data.success) {
            showToast(`搜索完成，发现 ${data.count} 条结果`, 'success');
            displayResults(data.results, 'latest-results');
            hideInfo();
        } else {
            showToast('搜索失败: ' + data.message, 'error');
            hideInfo();
        }
    } catch (error) {
        showToast('搜索失败: ' + error.message, 'error');
        hideInfo();
    }
}

// 加载结果
async function loadResults() {
    try {
        const response = await fetch(`${API_BASE}/results?limit=100`);
        const data = await response.json();

        displayResults(data.results, 'all-results');
    } catch (error) {
        console.error('加载结果失败:', error);
    }
}

// 刷新结果
async function refreshResults() {
    showToast('正在刷新...', 'success');
    await loadResults();
}

// 清空结果
async function clearResults() {
    if (!confirm('确定要清空所有历史记录吗？')) {
        return;
    }

    try {
        const response = await fetch(`${API_BASE}/results/clear`, {
            method: 'POST'
        });

        const data = await response.json();

        if (data.success) {
            showToast('历史记录已清空', 'success');
            loadResults();
        } else {
            showToast('清空失败', 'error');
        }
    } catch (error) {
        showToast('清空失败: ' + error.message, 'error');
    }
}

// 显示结果
function displayResults(results, containerId) {
    const container = document.getElementById(containerId);

    if (!results || results.length === 0) {
        container.innerHTML = '<p class="empty-state">暂无结果</p>';
        return;
    }

    // 应用筛选（仅在all-results时）
    let filteredResults = results;
    if (containerId === 'all-results') {
        const filterKeyword = document.getElementById('filter-keyword')?.value.toLowerCase();
        const filterType = document.getElementById('filter-type')?.value;

        if (filterKeyword) {
            filteredResults = filteredResults.filter(r =>
                r.keyword.toLowerCase().includes(filterKeyword) ||
                r.title?.toLowerCase().includes(filterKeyword) ||
                r.content.toLowerCase().includes(filterKeyword)
            );
        }

        if (filterType) {
            filteredResults = filteredResults.filter(r => r.type === filterType);
        }
    }

    container.innerHTML = filteredResults.map(result => `
        <div class="result-item">
            <div class="result-header">
                <span class="result-type ${result.type}">${result.type === 'post' ? '帖子' : '评论'}</span>
                <span class="result-keyword">关键词: ${result.keyword}</span>
            </div>
            ${result.title ? `<div class="result-title">${escapeHtml(result.title)}</div>` : ''}
            <div class="result-content">${escapeHtml(result.content.substring(0, 300))}${result.content.length > 300 ? '...' : ''}</div>
            <div class="result-meta">
                <span>👤 ${escapeHtml(result.author)}</span>
                <span>📍 r/${escapeHtml(result.subreddit)}</span>
                <span>⬆ ${result.score}</span>
                ${result.num_comments ? `<span>💬 ${result.num_comments}</span>` : ''}
                <span>🕐 ${new Date(result.created_utc).toLocaleString('zh-CN')}</span>
            </div>
            <a href="${result.url}" target="_blank" class="result-link">在Reddit上查看 →</a>
        </div>
    `).join('');
}

// 添加筛选事件监听
document.addEventListener('DOMContentLoaded', function() {
    const filterKeyword = document.getElementById('filter-keyword');
    const filterType = document.getElementById('filter-type');

    if (filterKeyword) {
        filterKeyword.addEventListener('input', () => {
            loadResults();
        });
    }

    if (filterType) {
        filterType.addEventListener('change', () => {
            loadResults();
        });
    }
});

// 保存邮件设置
function saveEmailSettings() {
    showToast('邮件设置需要在.env文件中配置，请参考.env.example文件', 'error');
}

// 显示提示信息
function showInfo(message) {
    const infoBox = document.getElementById('monitor-info');
    infoBox.textContent = message;
    infoBox.classList.add('show');
}

function hideInfo() {
    const infoBox = document.getElementById('monitor-info');
    infoBox.classList.remove('show');
}

// Toast通知
function showToast(message, type = 'success') {
    const toast = document.getElementById('toast');
    toast.textContent = message;
    toast.className = `toast ${type} show`;

    setTimeout(() => {
        toast.classList.remove('show');
    }, 3000);
}

// HTML转义
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}

// VOC分析功能
async function performAnalysis() {
    const loadingDiv = document.getElementById('analysis-loading');
    const resultsDiv = document.getElementById('analysis-results');
    const emptyDiv = document.getElementById('analysis-empty');

    // 显示加载状态
    loadingDiv.style.display = 'block';
    resultsDiv.style.display = 'none';
    emptyDiv.style.display = 'none';

    try {
        const response = await fetch(`${API_BASE}/analyze`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})  // 使用历史记录进行分析
        });

        const data = await response.json();

        if (data.success) {
            displayAnalysis(data.analysis);
            showToast('分析完成', 'success');
        } else {
            showToast(data.message, 'error');
            emptyDiv.style.display = 'block';
        }
    } catch (error) {
        showToast('分析失败: ' + error.message, 'error');
        emptyDiv.style.display = 'block';
    } finally {
        loadingDiv.style.display = 'none';
    }
}

// 导出HTML报告
async function exportReport() {
    showToast('正在生成报告...', 'info');

    try {
        const response = await fetch(`${API_BASE}/export`, {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({})  // 使用历史记录进行分析和导出
        });

        if (response.ok) {
            // 获取HTML内容
            const htmlBlob = await response.blob();

            // 创建下载链接
            const url = window.URL.createObjectURL(htmlBlob);
            const a = document.createElement('a');
            a.href = url;

            // 从响应头获取文件名，或使用默认名称
            const contentDisposition = response.headers.get('Content-Disposition');
            let filename = 'reddit_voc_report.html';
            if (contentDisposition) {
                const filenameMatch = contentDisposition.match(/filename[^;=\n]*=((['"]).*?\2|[^;\n]*)/);
                if (filenameMatch && filenameMatch[1]) {
                    filename = filenameMatch[1].replace(/['"]/g, '');
                }
            }

            a.download = filename;
            document.body.appendChild(a);
            a.click();

            // 清理
            window.URL.revokeObjectURL(url);
            document.body.removeChild(a);

            showToast('报告已导出！', 'success');
        } else {
            const data = await response.json();
            showToast(data.message || '导出失败', 'error');
        }
    } catch (error) {
        showToast('导出失败: ' + error.message, 'error');
    }
}

function displayAnalysis(analysis) {
    const resultsDiv = document.getElementById('analysis-results');
    resultsDiv.style.display = 'block';

    // 显示统计数据
    document.getElementById('total-items').textContent = analysis.total_items;
    document.getElementById('avg-score').textContent = analysis.statistics.average_score || 0;
    document.getElementById('avg-comments').textContent = analysis.statistics.average_comments || 0;

    // 显示情感分析
    const sentiment = analysis.sentiment;
    document.getElementById('positive-bar').style.width = sentiment.positive.percentage + '%';
    document.getElementById('positive-percent').textContent = sentiment.positive.percentage + '%';
    document.getElementById('neutral-bar').style.width = sentiment.neutral.percentage + '%';
    document.getElementById('neutral-percent').textContent = sentiment.neutral.percentage + '%';
    document.getElementById('negative-bar').style.width = sentiment.negative.percentage + '%';
    document.getElementById('negative-percent').textContent = sentiment.negative.percentage + '%';

    // 显示关键词
    const keywordsContainer = document.getElementById('keywords-container');
    keywordsContainer.innerHTML = analysis.keywords.map(kw => `
        <div class="keyword-tag">
            <div class="keyword-word">${escapeHtml(kw.word)}</div>
            <div class="keyword-count">${kw.count} 次</div>
        </div>
    `).join('');

    // 显示主题分类
    const topicsContainer = document.getElementById('topics-container');
    topicsContainer.innerHTML = Object.entries(analysis.topics).map(([name, count]) => `
        <div class="topic-card">
            <div class="topic-name">${escapeHtml(name)}</div>
            <div class="topic-count">${count}</div>
        </div>
    `).join('');

    // 显示Top Subreddits
    const subredditsContainer = document.getElementById('subreddits-container');
    subredditsContainer.innerHTML = analysis.statistics.top_subreddits.map(sub => `
        <div class="list-item">
            <span class="list-item-name">r/${escapeHtml(sub.name)}</span>
            <span class="list-item-count">${sub.count}</span>
        </div>
    `).join('');

    // 显示词云
    const wordcloudContainer = document.getElementById('wordcloud-container');
    wordcloudContainer.innerHTML = analysis.wordcloud_data.map(word => {
        const fontSize = Math.min(12 + word.weight / 5, 40);
        const color = `hsl(${Math.random() * 360}, 70%, 50%)`;
        return `<span class="word-item" style="font-size: ${fontSize}px; color: ${color}">${escapeHtml(word.text)}</span>`;
    }).join('');

    // 显示讨论主题
    const themesContainer = document.getElementById('themes-container');
    if (analysis.discussion_themes && analysis.discussion_themes.length > 0) {
        themesContainer.innerHTML = analysis.discussion_themes.map(theme => `
            <div class="theme-item">
                <span class="theme-phrase">"${escapeHtml(theme.phrase)}"</span>
                <span class="theme-count">${theme.count}次</span>
            </div>
        `).join('');
    } else {
        themesContainer.innerHTML = '<p class="empty-state">暂无高频词组</p>';
    }

    // 显示关键词对比
    const comparisonContainer = document.getElementById('keyword-comparison-container');
    const keywordData = Object.values(analysis.keyword_breakdown);
    if (keywordData.length > 0) {
        comparisonContainer.innerHTML = '<div class="keyword-comparison-grid">' +
            keywordData.map(data => `
                <div class="keyword-comparison-card">
                    <h4>关键词: ${escapeHtml(data.keyword)}</h4>
                    <div class="comparison-stat">
                        <span class="comparison-stat-label">数据量:</span>
                        <span class="comparison-stat-value">${data.count}</span>
                    </div>
                    <div class="comparison-stat">
                        <span class="comparison-stat-label">平均得分:</span>
                        <span class="comparison-stat-value">${data.avg_score}</span>
                    </div>
                    <div class="comparison-stat">
                        <span class="comparison-stat-label">平均评论:</span>
                        <span class="comparison-stat-value">${data.avg_comments}</span>
                    </div>
                    <div class="comparison-stat">
                        <span class="comparison-stat-label">情感:</span>
                        <span class="comparison-stat-value">
                            👍${data.positive} 😐${data.neutral} 👎${data.negative}
                        </span>
                    </div>
                    ${data.top_subreddits.length > 0 ? `
                        <div class="comparison-stat">
                            <span class="comparison-stat-label">Top Subreddit:</span>
                            <span class="comparison-stat-value">r/${data.top_subreddits[0].name}</span>
                        </div>
                    ` : ''}
                    ${data.sample_titles.length > 0 ? `
                        <div class="comparison-sample-titles">
                            <h5>样例标题:</h5>
                            ${data.sample_titles.map(title => `
                                <div class="comparison-sample-title">${escapeHtml(title)}</div>
                            `).join('')}
                        </div>
                    ` : ''}
                </div>
            `).join('') +
            '</div>';
    } else {
        comparisonContainer.innerHTML = '<p class="empty-state">暂无关键词对比数据</p>';
    }

    // 显示内容样例
    const samplesContainer = document.getElementById('content-samples-container');
    if (analysis.content_samples && analysis.content_samples.length > 0) {
        samplesContainer.innerHTML = analysis.content_samples.map(sample => `
            <div class="content-sample-card">
                <div class="content-sample-header">
                    <span class="content-sample-type ${sample.type}">${sample.type === 'post' ? '帖子' : '评论'}</span>
                    <span class="content-sample-score">⬆ ${sample.score}</span>
                </div>
                ${sample.title ? `<div class="content-sample-title">${escapeHtml(sample.title)}</div>` : ''}
                <div class="content-sample-content">${escapeHtml(sample.content)}</div>
                <div class="content-sample-meta">
                    <span>👤 ${escapeHtml(sample.author)}</span>
                    <span>📍 r/${escapeHtml(sample.subreddit)}</span>
                    ${sample.keyword ? `<span>🔍 ${escapeHtml(sample.keyword)}</span>` : ''}
                </div>
                <a href="${sample.url}" target="_blank" class="content-sample-link">查看原文 →</a>
            </div>
        `).join('');
    } else {
        samplesContainer.innerHTML = '<p class="empty-state">暂无内容样例</p>';
    }
}
