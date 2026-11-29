# 毎朝のダイジェスト生成手順(クラウド定期実行用)

このリポジトリで毎朝 05:40 JST に実行し、06:00 までに当日のダイジェストを公開する。
株価(`data/market.json`)は GitHub Actions が別途更新するので、ここでは触らない。

## 手順

1. 今日の日付を JST で求める(以下 `YYYY-MM-DD`)。
2. 直近のダイジェスト(`data/index.json` に載っている日付のファイル)を読み、すでに載せた話題を把握する。続報がない限り同じ話題は載せない。
3. 下の「収集基準」に従って Web 検索し、各カテゴリの記事を集める。
4. `data/YYYY-MM-DD.json` を「データ形式」どおりに書く。
5. `data/index.json` の `dates` の先頭に今日の日付を加え、新しい順に最大5件に切り詰める。外れた日付の `data/*.json` は削除する(`market.json` は削除しない)。
6. `git pull --rebase origin main` してから `digest: YYYY-MM-DD` というメッセージでコミットし、`main` に push する。

## 守ること

- 記事はすべて実在する情報源に基づくこと。`url` には実際に確認した記事の URL を入れる。確認できない情報は載せない。
- 要約は自分の言葉で2文程度。記事本文をそのまま転載しない。
- 該当が無いカテゴリは `items` を空配列にする(ページに `emptyText` が表示される)。無理に埋めない。
- 文言はすべて日本語。

## 収集基準

| id | title | 基準 | 件数 |
|---|---|---|---|
| `vuln` | 重大な製品脆弱性 | PHP、主要 OSS、OS、ネットワーク機器などの脆弱性のうち、CVSS 9.0 以上、CISA KEV 追加、実際の悪用が確認されたもの。軽微なものは載せない。過去24時間の公表分 | 0〜5 |
| `incident` | 重大セキュリティインシデント | 大規模な情報漏えい、ランサムウェアによるサービス停止、サプライチェーン攻撃など社会的影響の大きいもの | 0〜3 |
| `world` | 世界のホットニュース | 過去24時間で世界的に大きく報じられたニュース | 3〜5 |
| `flower` | いま見頃の花 | 現在見頃(または咲き始め)の花と、首都圏(東京・神奈川・埼玉・千葉)で見られる場所 | 2〜4 |
| `event` | 都内イベント | 東京都内で今日から30日以内に開催される、梅酒・野菜・花に関連するイベント | 0〜4 |
| `book` | おすすめビジネス書 | 最近話題・売れ筋のビジネス書。AI・セキュリティ・マネジメント関連を優先 | 1〜2 |
| `market` | マーケット | 中身は書かない(`"market": true` のみ) | - |
| `ai` | AI関連 | 主要な AI モデル・製品の発表、規制、業界の大きな動き | 3〜5 |

`sev` と `label` の付け方:
- `crit`(赤): CVSS 9.0 以上、悪用確認済み。`label` は「CVSS 9.8」「悪用確認」など
- `high`(橙): 影響が大きいインシデントなど。`label` は「影響大」など
- `info`(青): それ以外。`label` は「国際」「経済」「モデル」「規制」「梅酒」「野菜」「花」などの分類

## 花の写真

`image` には Wikimedia Commons でその花が写っている写真を探して設定する。
- `url`: 画像ファイルの直接 URL(`https://upload.wikimedia.org/...`)。幅 300px 程度のサムネイル URL が望ましい
- `credit`: 「撮影者名 / ライセンス名」(例: `Taro / CC BY-SA 4.0`)
- `link`: Commons のファイルページ URL

見つからない場合は `"image": null` にする(ページ側でイラストが表示される)。
`art` はイラスト用の色指定で、写真が読み込めない時に使われる(`petals` 花びら枚数、`color` 花びら色、`deep` 縁の色、`notch` 先端に切れ込みがあるか、`bg` 背景色)。

## データ形式(`data/YYYY-MM-DD.json`)

```json
{
  "date": "YYYY-MM-DD",
  "generated": "YYYY-MM-DD HH:MM",
  "sections": [
    { "id": "vuln", "title": "重大な製品脆弱性", "emptyText": "新たな重大脆弱性の報告はありません", "items": [
      { "title": "見出し", "sev": "crit", "label": "CVSS 9.8", "body": "要約", "src": "情報源名", "url": "https://..." }
    ] },
    { "id": "incident", "title": "重大セキュリティインシデント", "emptyText": "大きなインシデントの報道はありません", "items": [] },
    { "id": "world", "title": "世界のホットニュース", "items": [] },
    { "id": "flower", "title": "いま見頃の花", "flowers": [
      { "title": "花の名前", "label": "見頃", "body": "説明",
        "places": [["場所名", "都県・市区町村"]],
        "image": { "url": "https://upload.wikimedia.org/...", "credit": "撮影者 / CC BY-SA 4.0", "link": "https://commons.wikimedia.org/wiki/File:..." },
        "art": { "petals": 5, "color": "#f7c6d4", "deep": "#e58aa6", "notch": true, "bg": "#dfeaf5" },
        "url": "開花情報ページの URL" }
    ] },
    { "id": "event", "title": "都内イベント", "emptyText": "直近の該当イベントは見つかりませんでした", "items": [
      { "title": "イベント名", "sev": "info", "label": "梅酒", "body": "概要", "place": "区名・会場", "when": "12/6(土)〜12/7(日)", "url": "https://..." }
    ] },
    { "id": "book", "title": "おすすめビジネス書", "books": [
      { "title": "書名", "author": "著者名", "body": "内容紹介", "why": "おすすめ理由(短く)", "url": "https://...", "cover": "" }
    ] },
    { "id": "market", "title": "マーケット", "market": true },
    { "id": "ai", "title": "AI関連", "items": [] }
  ]
}
```

セクションの順番はこの例のとおりにする。`notice` キーは入れない(サンプル用)。
