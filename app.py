import re
from collections import Counter
from datetime import datetime, timedelta, timezone
from math import isqrt

import requests

JST = timezone(timedelta(hours=9))
JOBS = {
    'vba': ('業務自動化の錬金術師', '⚗️', 'マクロ・エクスプロージョン'),
    'vb': ('システムの騎士', '🛡️', 'イベント・ブレード'),
    'vb.net': ('システムの騎士', '🛡️', 'イベント・ブレード'),
    'python': ('自動化の魔導士', '🧙', 'パイソン・ストライク'),
    'sql': ('データベースの賢者', '📚', 'アルティメットJOIN'),
    'javascript': ('非同期の幻術師', '🔮', '非同期イリュージョン'),
    'typescript': ('型の守護騎士', '🛡️', 'タイプ・シールド'),
    'java': ('重装騎士', '⚔️', 'オブジェクト・シールド'),
    'aws': ('天空の召喚士', '☁️', 'クラウド・バースト'),
    'docker': ('コンテナ召喚士', '📦', 'コンテナ・サモン'),
    'linux': ('黒衣の魔術師', '🧙', 'コマンド・ストーム'),
    'ai': ('未来の預言者', '🔮', 'プロンプト・マジック'),
}


def fetch_articles(user_id):
    url = f'https://qiita.com/api/v2/users/{user_id}/items'
    articles = {}
    for page in range(1, 101):
        response = requests.get(url, params={'page': page, 'per_page': 100}, timeout=15)
        response.raise_for_status()
        batch = response.json()
        for article in batch:
            articles[article['id']] = article
        total = response.headers.get('Total-Count')
        if len(batch) < 100 or (total and len(articles) >= int(total)):
            return list(articles.values())
        if total is None and 'next' not in response.links:
            return list(articles.values())
    raise ValueError('APIの取得上限に達しました。全件を集計できません。')


def analyze(articles):
    count = len(articles)
    likes = sum(a['likes_count'] for a in articles)
    comments = sum(a['comments_count'] for a in articles)
    tags = Counter(t['name'].casefold() for a in articles for t in a['tags'])
    months = {datetime.fromisoformat(a['created_at']).astimezone(JST).strftime('%Y-%m') for a in articles}
    ranked = sorted(tags, key=lambda tag: (-tags[tag], tag))
    main_tag = next((tag for tag in ranked if tag in JOBS), None)
    job = JOBS.get(main_tag, ('知識の冒険者' if count else '旅立ちの冒険者', '🧭', 'ナレッジ・クエスト'))
    exp = count * 100 + likes * 10
    level = min(99, 1 + isqrt(exp // 10))
    stats = {
        '執筆力': min(100, count * 2),
        '発信力': min(100, likes // 4),
        '交流力': min(100, comments * 2),
        '探索力': min(100, len(tags) * 5),
        '継続力': min(100, len(months) * 5),
    }
    badges = [name for condition, name in [
        (count >= 1, 'はじまりの冒険者'),
        (count >= 10, '知識の探求者'),
        (count >= 100, '百戦錬磨の執筆者'),
        (likes >= 100, '愛されし冒険者'),
        (likes >= 1000, '伝説の語り部'),
        (len(tags) >= 7, '七色の技術者'),
        (level == 99, '伝説の冒険者'),
    ] if condition]
    return dict(count=count, likes=likes, comments=comments, tags=tags, exp=exp,
                level=level, main_tag=main_tag, job=job, stats=stats, badges=badges)


def main():
    import streamlit as st

    st.set_page_config(page_title='Qiita Quest', page_icon='⚔️')
    st.title('⚔️ Qiita Quest')
    st.caption("あなたの技術記事が冒険の記録に！")
    st.caption('公開記事を使った遊びの診断です。技術力そのものは評価しません。')
    cached_fetch = st.cache_data(ttl=600, max_entries=100, show_spinner=False)(fetch_articles)
    with st.form('quest'):
        user_id = st.text_input('QiitaユーザーID', placeholder='qiita').strip().lstrip('@')
        submitted = st.form_submit_button('冒険をはじめる')
    if not submitted:
        return
    if not re.fullmatch(r'[A-Za-z0-9_-]+', user_id):
        st.error('有効なQiitaユーザーIDを入力してください。')
        return
    try:
        with st.spinner('冒険の記録を集めています…'):
            result = analyze(cached_fetch(user_id))
    except requests.HTTPError as e:
        code = e.response.status_code if e.response is not None else None
        st.error({404: 'ユーザーが見つかりません。', 429: 'APIの利用上限です。時間をおいて再試行してください。'}.get(code, 'Qiita APIからデータを取得できませんでした。'))
        return
    except (requests.RequestException, ValueError, KeyError, TypeError):
        st.error('データの取得・集計に失敗しました。時間をおいて再試行してください。')
        return
    job, icon, skill = result['job']
    with st.container(border=True):
        left, right = st.columns([1, 3])
        left.title(icon)
        right.subheader(f"Lv. {result['level']}  {job}")
        right.write(f'@{user_id}')
        right.caption(f'職業タグ：{result["main_tag"] or "未分類"}')
        cols = st.columns(3)
        cols[0].metric('投稿記事数', result['count'])
        cols[1].metric('いいね数', result['likes'])
        cols[2].metric('経験値 EXP', result['exp'])
        for label, score in result['stats'].items():
            st.progress(score, text=f'{label}：{score} / 100')
        st.write(f'**必殺技：{skill}**')
        st.write('**獲得称号**')
        st.write(' / '.join(result['badges']) or 'これから冒険が始まります！')
    st.caption('取得時点の公開記事を集計しています。')
    st.subheader('技術タグ TOP 5')
    for tag, n in result['tags'].most_common(5):
        st.write(f'{tag}：{n}件')


if __name__ == '__main__':
    main()
