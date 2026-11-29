# 毎朝のダイジェスト生成手順(クラウド定期実行用)

このリポジトリで毎朝 05:40 JST に実行し、06:00 までに当日のダイジェストを公開する。
株価(`data/market.json`)は GitHub Actions が別途更新するので、ここでは触らない。

## 手順

1. 今日の日付を JST で求める(以下 `YYYY-MM-DD`)。
2. 直近のダイジェスト(`data/index.json` に載っている日付のファイル)を読み、すでに載せた話題を把握する。続報がない限り同じ話題は載せない。
   - **今日の `data/YYYY-MM-DD.json` がすでにある場合**(同じ日の再実行)は、既存の中身を引き継がず、**全カテゴリを最初から集め直して上書きする**。このとき今日のファイルは「すでに載せた話題」に含めない(前日以前のファイルだけを見る)。`data/index.json` に今日の日付を重複して入れない。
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

### カテゴリ別の探し方

「過去24時間」の条件は `vuln` `incident` `world` `ai` だけに適用する。`flower` `event` `book` はニュースではないので、公開日が古くても**今の時期に当てはまる情報**なら載せてよい。この3つは空にしやすいので、1回の検索で諦めず、下の情報源を最低3か所は当たってから判断する。

- `flower`: 季節の花の一般知識(今の時期に見頃を迎える花)から候補を挙げ、首都圏の公園・庭園の公式サイトや花の名所紹介サイトで「その花が今年いつ見頃か/どこで見られるか」を確認する。
  情報源の例: 東京都公園協会「公園へ行こう!」(tokyo-park.or.jp)、国営昭和記念公園(showakinen-koen.jp)、ウォーカープラス(walkerplus.com)、いこーよ(iko-yo.net)、各公園の公式サイト
- `event`: 開催期間が今日から30日以内に含まれるもの(開催中も可)。常設・定期開催のマルシェ(毎週末のファーマーズマーケットなど)も対象。
  情報源の例: ウォーカープラスのイベント情報、Let's Enjoy Tokyo(enjoytokyo.jp)、Time Out Tokyo(timeout.jp)、PR TIMES(prtimes.jp)、主催者の公式サイト
- `book`: 直近1か月以内に公開された売れ筋ランキングや書評から選ぶ。前日までに紹介した本は載せない。
  情報源の例: 日経BOOKプラス(bookplus.nikkei.com)の書店ランキング、honto、紀伊國屋書店、ダイヤモンド・オンライン、東洋経済オンラインの書評
- `world`: BBC・Reuters・AP・Guardian・NHK は取得できないことがある。取得できない場合は、Al Jazeera、DW、France 24、CNN、The Japan Times、nippon.com、日本経済新聞、共同通信、時事通信など、取得できた**報道機関の記事**を使う。ニュースのまとめサイトや個人ブログは使わない。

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
`generated` には実際にファイルを書いた日時(JST、`TZ=Asia/Tokyo date '+%F %H:%M'`)を入れる。
`flower` と `book` が空のときも `emptyText` を付ける(例: 「今日確認できた見頃情報はありません」)。
