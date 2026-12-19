# 設定

すべての設定は環境変数で、通常は `.env` に書きます（`.env.example` を参照）。変更したらコンテナを再起動してください。

| 変数 | 必須 | 既定値 | 説明 |
|---|---|---|---|
| `SITE_URL` | はい | – | `https://` を含む公開 URL。セキュアな Cookie と HSTS を有効にし、通知内のリンクにも使われます。 |
| `SECRET_KEY` | はい | – | 32 文字以上のランダムな文字列（`openssl rand -hex 32`）。セッション Cookie に署名します。変更すると全員がサインアウトされます。これがないとアプリは起動しません。 |
| `SETUP_TOKEN` | 初回 | – | `/setup` 用の 1 回限りのトークン。最初の管理者ができたら削除します。 |
| `SITE_NAME` | | `Story Shelf` | あらゆる場所とインストールしたアプリに表示される名前。 |
| `SITE_TAGLINE` | | – | サインインページで名前の下に表示される 1 行。 |
| `DEFAULT_UI_LANG` | | `en` | まだ言語を選んでおらず、ブラウザーも利用可能な言語のいずれも要求しない訪問者向けの画面の言語（`en`、または `app/locales` にある任意の言語。[翻訳](translating.md) を参照）。 |
| `DEFAULT_LANGUAGE` | | `en` | 投稿で指定されていないときの本の言語。新しいメンバーも、この言語と英語を好みの本の言語として始めます。 |
| `TG_API_ID` / `TG_API_HASH` | Telegram 用 | – | my.telegram.org から取得。 |
| `TG_BOT_TOKEN` | Telegram 用 | – | @BotFather から取得。 |
| `TG_CHANNEL` | Telegram 用 | – | `-100…` の id（非公開）または `@name`（公開）。複数のチャンネルはカンマで区切ります。最初のものがメインです（[詳細](telegram.md#more-than-one-channel)）。 |
| `TG_SOURCE_CHANNEL` | | – | 本が最初の `TG_CHANNEL` にコピーされる、読み取り専用のチャンネル（[詳細](telegram.md#copy-books-from-a-read-only-channel)）。ボットはそこに投稿しません。 |
| `TG_CHANNEL_INVITE` | | – | 本のページと設定に表示される招待リンク。チャンネルが複数ある場合は、チャンネルごとに 1 つずつ、`TG_CHANNEL` と同じ順にカンマ区切りで指定します。 |
| `TG_ADMIN_CHAT` | | – | 通知を受け取るあなたの Telegram ユーザー id。 |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | *Import from a link* 用の audiobook-dl プログラム（Docker イメージにインストール済み）。空にすると機能はオフ。 |
| `IMPORT_TIMEOUT_MIN` | | `180` | インポートのダウンロードはこの分数で停止します。 |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | *Import from a link* で Spotify のリンクを扱うための spotDL（Docker イメージにインストール済み）。各メンバーは自分の Spotify アプリのキー（*Logins* に保存）でインポートします。管理者は代わりに `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` を使えます。 |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | YouTube がサインインした訪問者にしか渡さない曲のための、任意の YouTube Cookie ファイル（Netscape 形式）。ファイルがあれば管理者に限り使われます（ほかのメンバーは *Logins* に自分のものを保存できます）。 |
| `SPOTDL_TIMEOUT_MIN` | | `10` | 曲のダウンロードはこの分数で停止します（そしてもう一度試します）。 |
| `MAX_FILE_MB` | | `2000` | これより大きいファイルはダウンロードされません（失敗として記録）。 |
| `MAX_EXTRACT_MB` | | `6000` | 展開後これを超えるアーカイブは拒否されます（zip 爆弾対策）。 |
| `MAX_EXTRACT_FILES` | | `3000` | これより多くのエントリーを含むアーカイブは拒否されます。 |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | 本の情報を探す場所（優先順）。空にするとオンライン検索をオフにします。管理者は *管理 → Metadata sources* でソースのオン・オフや順番も変更でき、その選択は *Use the server setting* が押されるまでこの設定より優先されます。下記を参照。 |
| `METADATA_COUNTRY` | | `us` | ストアを検索する国の 2 文字のコード（Storytel、Spotify、Apple）。 |
| `BOOKBEAT_MARKET` | | – | BookBeat があなたの国の市場に付けている名前（`germany`、`sweden` など）。ないと BookBeat はスキップされます。 |
| `PREVIEW_SECONDS` | | `30` | プレビューの長さ。 |
| `YOTO_ZIPS` | | `1` | `0` にするとボットは [Yoto ZIP](telegram.md#yoto-zips) を投稿しません。 |
| `YOTO_MAX_ZIP_MB` | | `1900` | Yoto ZIP の最大サイズ。これより大きい本はパートに分割されます。Telegram のボットがアップロードできるのは最大 2000 MB です。 |
| `YOTO_CLIENT_ID` | | – | [dashboard.yoto.dev](https://dashboard.yoto.dev) にあるあなたのアプリのクライアント ID。**Yotoに入れる** を有効にします。[下記](#put-on-my-yoto) を参照。 |
| `YOTO_CLIENT_SECRET` | | – | Yoto アプリにシークレットがある場合のみ。PKCE を使うアプリ（一般的な種類）にはありません。 |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Spotify を [メタデータソース](#metadata-sources) として使うための [developer.spotify.com](https://developer.spotify.com/dashboard) のアプリ（名前は自由、リダイレクト URL 不要）。サインインするのはアプリだけで、Spotify アカウントは連携されません。 |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | *Yotoに入れる* のために、メンバーのブラウザーが本人のアカウントで Telegram にサインインするときに使うアプリ id。[my.telegram.org](https://my.telegram.org) で専用のアプリを作ることもできます。 |
| `YOTO_UPLOAD_ORIGIN` | | Yoto のアップロード先ホスト | ブラウザーがトラックをアップロードする先。Yoto が移転した場合にのみ変更します（[下記](#put-on-my-yoto) を参照）。 |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | `X-Forwarded-For` を信頼するプロキシのアドレス（IP ごとのレート制限用）。プロキシのアドレス/サブネットを指定し、アプリのポートに到達できる場合は決して `*` にしないでください。 |
| `DATA_DIR` | | `/data` | データベースとメディアの置き場所（コンテナ内）。 |
| `DEV_MODE` | | – | `1` にすると `SECRET_KEY` なしで動かせます。**開発専用。** |

## メタデータソース

| ソース | 得意なもの | 備考 |
|---|---|---|
| `storytel` | 多くの言語のオーディオブック：ナレーター、シリーズと巻、説明、出版社、ISBN、640 px のカバー | 公開されている検索エンドポイント。公式 API ではありません |
| `bookbeat` | 同じ種類のデータ。セカンドオピニオン | 公開されている検索エンドポイント。1 分あたり最大 10 回の検索（アプリが待機） |
| `spotify` | アルバムとしての子ども向け音楽・オーディオドラマ（曲数、年、640 px のカバー）とオーディオブック（著者、ナレーター、説明） | 公式 Web API。`SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` が必要（ないとスキップ） |
| `apple` | 子ども向け音楽アルバム（曲、曲数、ジャンル、1000 px のカバー）と `METADATA_COUNTRY` の Apple ストアのオーディオブック | 公式の公開 iTunes Search API、キー不要。1 分あたり約 20 回の検索（アプリが待機） |
| `librivox` | 無料のパブリックドメイン録音 | 公式 API |
| `openlibrary` | 本全般、主に英語 | 公式 API |

Storytel と BookBeat のエンドポイントは、それぞれの公式サイト自身が使っているものです。予告なく変わることがあります。あるソースが失敗しても、ほかのソースは動き続け、インポートが止まることはありません。インポート時には本ごとに 1 回の検索が行われ、それに加えて管理者が手動で検索したぶんがあります。

上記のものも含め、各ソースは、どこを検索し、答えのどこに情報があるかを記述した JSON ファイルです。アプリ自身のファイルは [`app/metadata_sources/`](../app/metadata_sources) にあります。

### Muziekweb

オランダの音楽図書館 Muziekweb には、子どもの歌、お話、オーディオドラマの CD がトラックリスト付きで揃っています。アルバムはオープンデータ（data.muziekweb.nl、ライセンス ODC-By：データは Muziekweb 提供）から見つけ、トラックリストはアルバムのページから読み取ります。*情報を探す*（カバー、年、長さ）と *Get track titles* で提示されますが、本の情報を自動で埋めることはありません。同じタイトルの CD でも別の録音であることが多いためです。アルバムのタイトルを繰り返すだけのトラックリストはスキップされます。

### 変わってしまったソースを直す

サイトが答えの形式を変えてソースが何も見つけられなくなっても、アプリの新しいバージョンは必要ありません。ソースのファイルを `app/metadata_sources/` から `DATA_DIR/sources/` に（同じファイル名で）コピーし、そこで修正して再起動します。`DATA_DIR/sources/` のファイルは、同じ名前のアプリのファイルより常に優先されます。誤りがある場合はアプリ自身のファイルが使われ、誤りはログに記録されます。修正を含むプルリクエストは歓迎です。そうすれば全員が恩恵を受けられます。

### 独自のソースを追加する

自国にしかない図書館の目録やストアも同じ方法で追加できます。JSON ファイル `DATA_DIR/sources/<name>.json` に記述し、`<name>` を `METADATA_SOURCES` に加えます（または *管理 → Metadata sources* でオンにします）。ファイルは起動時に読み込まれ、誤りのあるファイルはスキップされてログに記録されます。例（架空の目録）：

```json
{
 "name": "Example Library",
 "interval": 2,
 "language": "en",
 "gives_ages": true,
 "hosts": {"site": ["catalogue.example.org"], "covers": ["img.example.org"]},
 "search": {
  "url": "https://catalogue.example.org/search",
  "params": {"q": "{title} {author}"},
  "retry_params": {"q": "{title}"},
  "type": "html",
  "items": "<li class=\"hit\">(.*?)</li>",
  "limit": 10,
  "fields": {
   "url": "href=\"(/title/[^\"]+)\"",
   "title": "<span class=\"title\">(.*?)</span>",
   "author": "<span class=\"creator\">(.*?)</span>",
   "description": "<p class=\"summary\">(.*?)</p>"
  }
 },
 "details": {
  "max": 3,
  "type": "html",
  "labels": ["Age", "Subjects", "Publisher", "Published", "ISBN"],
  "fields": {
   "age_groups": {"after_label": "Age"},
   "subjects": {"after_label": "Subjects"},
   "publisher": {"after_label": "Publisher", "before": ","},
   "isbn": {"after_label": "ISBN", "pattern": "97[89]\\d{10}"},
   "year": {"after_label": "Published", "pattern": "\\d{4}"},
   "cover_url": "<img src=\"(https://img\\.example\\.org/[^\"]+)\" class=\"main\""
  }
 }
}
```

- **`name`** は *情報を探す* に表示されます。**`interval`** は 2 つのリクエストの間の最小秒数です。**`language`** は結果に言語がないときのその本の言語です。**`gives_ages`** を指定すると、*Complete missing details* が年齢を問い合わせるソースの 1 つになります。**`themes_from_text`** はタイトルと説明の単語からもテーマを取ります（指定しない場合はソースの主題とタグから取ります）。**`requires`** には、それがないとソースがスキップされる設定（`BOOKBEAT_MARKET` など）を並べます。
- **`hosts`**：ソースが接続してよい唯一のホスト。`site`（検索と、メンバーに表示するリンク）、`api`（検索のみ）、`covers`（画像）。すべて https を通ります。
- **`search`**：1 つのリクエスト、または結果をまとめる複数リクエストのリスト。
  - `url` と `params`。パラメーターには `{title}`、`{author}`、`{simple_title}`（つなぎの語を除いたタイトル）、`{norm_title}`（小文字、句読点なし）、`{author_slug}`（サイトがアドレスに名前を書くときの形での最初の著者：`annie-m-g-schmidt`）、`{country}` / `{COUNTRY}`（`METADATA_COUNTRY`）、`{setting:NAME}`（`.env` の設定。シークレットは拒否されます）を使えます。空になったパラメーターは省かれます。著者ごとに本を並べるサイト向けに、`url` のパスでも設定以外の同じ値を使えます（`https://shop.example.org/author/{author_slug}`）。そのいずれかが空ならリクエストはスキップされます。値がホスト名や `url` のクエリに入ることはありません。クエリの値は `params` に書きます。
  - `retry_params` は何も見つからなかったときに試されます。`"fallback": true` のリクエストはその後でのみ試されます。`"if": "author"` は著者がいないときにリクエストをスキップします。
  - `type` は `html` か `json` です。`items` は答えを結果に切り分けます。HTML なら正規表現（その最初のグループが 1 つの結果）、JSON なら `results` のようなパスです。`limit` は使う結果の数です。1 つの答えに複数の種類の結果がある場合は `results` に `{"items": …, "fields": …}` のリストを指定します。
- **`fields`**（ファイルの先頭）：ソースのすべてのリクエストで共通のフィールド。
- **`details`**（任意）：上位 `max` 件の結果について、結果の `url` のページを読み込んでさらにフィールドを得ます。`"lazy": true` にすると、使われる直前の一致についてのみ読み込みます（Storytel のタグはこの方式です）。
- **`tracks`**（任意）：本が一致したアイテムのトラック（エピソード、チャプター、曲）を一覧にする方法。管理画面の *Get track titles* で使います。エントリーのリストで、`link` のパターンが本のリンクに一致し、トラックを返す最初のエントリーが使われます。各エントリーには `link`（`id` という名前のグループを持つ正規表現）、`url` と `params`（JSON。`{id}`、`{country}`、`{COUNTRY}` を使えます）、`items`（リストへのパス）、`fields`（`title`、任意で秒単位の `duration`、`date`、`number`）があり、任意で `next`（ソース自身のホスト上の次ページのアドレスへのパス）と `sort`（`date` または `number`）があります。タイトルは本のトラックにタイトルと長さで対応付けられ、順番で対応付けられることはありません：

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **フィールド**：`id`、`title`、`author`、`narrator`、`description`、`series`、`series_part`、`publisher`、`isbn`、`language`（コード、言語名、または MARC コード）、`year`、`cover_url`、`url`、`category`、`tracks`、`duration`（秒）、さらに `age_groups` と `subjects`（リスト：`2-4` のような年齢と、テーマ・カテゴリー・年齢になる主題やタグ）。フィールドは次のいずれかです：
  - 正規表現（HTML。最初のグループ、または一致全体）
  - パス（JSON）：`name`、`authors[].name`、`people[role=author].name`（`role` が `author` と等しいか、それを含むリスト項目のみ）
  - `{"after_label": "Age"}`（HTML）：ページ上でそのラベルの後に続く、`labels` の次のラベルまでのテキスト行。ラベルのリストを指定するとすべて読み取ります
  - またはこれらのリスト：最初に何かを見つけたものが使われます。

  オブジェクトとして書いたフィールドには、さらに次を指定できます：`pattern`（一致した部分だけを残す。グループがあれば最初のグループ）、`before`（ある文字で切る）、`replace`（`[pattern, replacement]` のリスト）、`format`（`"https://example.org{}"`、オブジェクトなら `"{first_name} {last_name}"`）、`join`（`", "` なら `true`、または区切り文字）、`limit`（最初のいくつかの値）、`single`（値がちょうど 1 つのときのみ）、`largest` + `take`（あるキーの値が最大のオブジェクトを選び、そのキーの 1 つを取る：最大の画像）、`divide`（ミリ秒を秒に）、`json`（テキストが JSON のリスト）。
- **`auth`**（任意）キーが必要な API 向け：`{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`。キーとシークレットはそれらの設定から読み込まれ、ファイルから読まれることはありません。

[`app/metadata_sources/`](../app/metadata_sources) のファイルですべてのオプションの使用例を見られます。いくつかの国向けの既製ファイルは [`examples/sources/`](../examples/sources) にあります。年齢、テーマ、カテゴリーはどのソースでも同じ方法で導き出されます。サイトを追加する前に利用規約を読み、`interval` は控えめにしてください。

## Yoto アイコンパック

Yoto ZIP のトラックアイコンは、Yoto の公開アイコンライブラリ（動物、乗り物、月など約 500 個のピクセルアイコン）から取ります。サーバーには Yoto アカウントは必要ありません。任意のパソコンでパックを 1 回ダウンロードし、データディレクトリにコピーします。

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

パックがない場合、各トラックにはピクセルの数字が付きます。アイコンは Yoto のもので、あなた自身の Yoto カード用の ZIP の中でのみ使われます。

## Yotoに入れる

`YOTO_CLIENT_ID` を設定すると、メンバーは **自分の** Yoto アカウントを連携し（設定 → Yoto、または本のページのボタン）、ブラウザー拡張機能なしで 1 タップで本を入れられます。**サーバーが音声をダウンロードしたり扱ったりすることは、一時的にも一切ありません**：

- 初回、メンバーは **自分のブラウザーで、自分のアカウントで** Telegram にサインインします（電話番号、コード、設定していれば 2 段階認証のパスワード）。ブラウザーは Telegram と直接通信し、セッションはそのブラウザー（IndexedDB）にだけ保存され、サーバーには届きません。*Sign out of Telegram on this device* で終了します。
- **Yotoに入れる** では、ブラウザーが本の Yoto ZIP をチャンネルから少しずつ読み込み（投稿自体が ZIP か音声ファイル 1 つならその投稿を）、各トラックを Yoto に直接アップロードします。メンバーはチャンネルに参加している必要があり、参加していなければページにそう表示されます。Yoto ZIP のない RAR や 7z の投稿はブラウザーでは読み込めません。
- 代わりに、端末に保存した Yoto ZIP や音声ファイルを選ぶこともできます。

ブラウザー側のクライアントは [mtcute](https://github.com/mtcute/mtcute)（MIT）で、`tools/tg-client/build.sh` によって `app/static/vendor/` にバンドルされます。誰かがボタンをタップしたときにだけ読み込まれます。Yoto には 1 回限りのアップロード先アドレスだけを問い合わせ、カバーとトラックごとのアイコンをアップロードして *Make Your Own* カードを作ります。100 トラックを超える本は複数のカードになります。メンバーは Yoto アプリでそのカードを空の Yoto カードにリンクします。進行状況は本のページに表示され、完了するとメンバーに通知が届きます。

このときページの Content-Security-Policy は、ブラウザーが Yoto のアップロード先アドレス（`YOTO_UPLOAD_ORIGIN`、既定値 `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`）と Telegram の Web サーバー（`wss://*.web.telegram.org`）に接続すること、そして WebAssembly（`'wasm-unsafe-eval'`、Telegram の暗号化用）だけを許可し、それ以外は何も許可しません。Yoto がいつか移転した場合、アップロードはログに「Yoto gave an unexpected upload address」と出て失敗します。そのときは `YOTO_UPLOAD_ORIGIN` に新しいアドレスを設定してください。

1. [dashboard.yoto.dev](https://dashboard.yoto.dev) にサインインしてアプリを作ります（または既存のものを使います）。
2. `https://<your SITE_URL>/yoto/callback` を **Allowed Callback URL** に追加します。
3. そのクライアント ID を `.env` の `YOTO_CLIENT_ID` に設定し、再起動します。

メンバーは Yoto 自体でサインインします（PKCE 付き OAuth）。ライブラリが Yoto のパスワードを見ることはありません。要求するのは `user:content:manage offline_access` だけで、トークンは `SECRET_KEY` から導いた鍵で暗号化して保存し（`SECRET_KEY` を変えると全員が連携し直すことになります）、そのメンバー自身のカードにのみ使います。トークンがブラウザーに渡ることはありません。*Disconnect Yoto* で削除されます。各メンバーが同時に送れる本は 3 冊までで、ブラウザーが完了しなかったアップロードは 6 時間後に打ち切られます。

トラックアイコン：編集者または管理者がそのトラックに選んだアイコン（本のトラック一覧でアイコンをタップ。寄稿者は自分が追加した本についてこれを行えます：Yoto のライブラリのアイコン、または自分の画像）、なければアイコンパックがインストールされている場合は Yoto の公開ライブラリから合うアイコン（アップロード不要）、なければサイトがそのトラックに表示しているアイコン、なければピクセルの数字です。独自のアイコンはメンバーごとに 1 回アップロードされます。

**複数の本を 1 枚のカードに（My cards）。** メンバーは複数の本を 1 枚のカードにまとめられます：シリーズ全体（シリーズページの *Make one Yoto card of this series*）、または短いお話をいくつか（本のページの *Add to a card with more books*）。各本はそのトラックを含む 1 つのチャプターになるので、プレーヤーのスキップボタンで次の本に進みます。本の一部のトラックだけを選ぶこともできます（*Or choose tracks*）。たとえばアルバムの数曲です。選んだトラックはそれぞれ独立したチャプターになり、選んだトラックだけがメンバーの Yoto に入ります。カードの説明には本と選んだトラックが並びます。同じものが 2 回アップロードされることはありません（カードのページはアップロードの直前に、トラックごとにまだ足りないものをサーバーに尋ねます）。Yoto は、どのカードにも入っていないアップロードをどれだけ保持するかを公表していないため、カードを Yoto に入れる前に、サーバーは Yoto に使用するトラックがまだあるかを（トラックごとに 1 日 1 回まで）問い合わせます。消えていたトラックは先にアップロードし直します。カードは、*Yotoに入れる* がメンバーのアカウントに残したトラックを再利用します。メンバーの Yoto にまだない本は、カードを Yoto に入れるときに、本人のブラウザーが本人の Telegram アカウントで先に入れます（その本単独のカードは作りません）。ブラウザーで Telegram を使っていない場合は、先にその本のページから Yoto に入れます。Yoto では 1 枚のカードに 100 トラックまで入ります。カードを変更して（順番、本、カバー）*Yotoのカードを更新* を押すと、同じカードが更新されます。カードを削除するときは、メンバーの Yoto アカウントからも削除するかを尋ねます（既定でチェック済み）。アップロード済みのトラックはアカウントに残るので、新しいカードで再び使えます。

誰かがトラックアイコンを変更すると、メンバーが *Yotoに入れる* で作ったカードは、最後の変更から 1 分後に新しいアイコンで Yoto に再送されます。変わるのはアイコンだけで、音声は Yoto に残ったままです。これにより、メンバーが Yoto アプリでそのカードに加えた変更（タイトル、順番）も上書きされます。Yoto ZIP と MYO Magic 拡張機能で作ったカードには手が届きません。そうしたメンバーは ZIP をもう一度インポートします（管理者は *Yoto ZIP を作り直す* で作り直せます）。

## データディレクトリ

```
data/
├── library.db            SQLite database (members, books, reviews, …)
├── library.db-wal/-shm   SQLite write-ahead log
├── telegram.session      Bot login session for Telegram
├── media/covers/         Re-encoded cover images
├── media/previews/       30 s MP3 previews
├── yoto-icons/           Optional icon pack for Yoto ZIPs
├── yoto-local/           Yoto ZIPs of local test imports (not in the channel)
└── tmp/                  Working folder while processing (emptied automatically)
```

所有者は uid/gid `10001`、モードは `700`。
