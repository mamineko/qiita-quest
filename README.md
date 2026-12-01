# ⚔️ Qiita Quest

あなたの技術記事が冒険の記録に！

## 概要

Qiitaの投稿履歴を分析し、RPG風のキャラクターを生成するWebアプリです。

## 主な機能

- QiitaユーザーIDによる診断
- 投稿記事数・いいね数の集計
- 経験値・レベルの計算
- 技術タグによる職業判定
- ステータス・必殺技・称号の表示

## 使用技術

- Python
- Streamlit
- requests
- Qiita API v2

## 実行方法

必要なライブラリをインストールします。

```bash
python -m pip install -r requirements.txt
```

アプリを起動します。

```bash
python -m streamlit run app.py
```

ブラウザで http://localhost:8501 にアクセスし、QiitaユーザーIDを入力してください。

## 注意事項

本アプリは技術発信活動をゲーム感覚で楽しむためのものです。エンジニアの実際の技術力を評価するものではありません。

## 参考資料

- [Qiita API v2](https://qiita.com/api/v2/docs)
- [Streamlit](https://streamlit.io/)

## ライセンス

MIT License
