# 配置

所有设置都是环境变量，通常写在 `.env` 中（见 `.env.example`）。修改后请重启容器。

| 变量 | 必填 | 默认值 | 说明 |
|---|---|---|---|
| `SITE_URL` | 是 | – | 公开 URL，包含 `https://`。启用安全 Cookie 和 HSTS，并用于通知中的链接。 |
| `SECRET_KEY` | 是 | – | ≥ 32 个随机字符（`openssl rand -hex 32`）。用于签名会话 Cookie。修改它会让所有人退出登录。没有它应用不会启动。 |
| `SETUP_TOKEN` | 首次运行 | – | `/setup` 的一次性令牌。第一个管理员创建后请删除。 |
| `SITE_NAME` | | `Story Shelf` | 在各处以及已安装应用中显示的名称。 |
| `SITE_TAGLINE` | | – | 登录页名称下方的一行文字。 |
| `DEFAULT_UI_LANG` | | `en` | 适用于尚未选择语言、且浏览器请求的语言都不在可用语言之列的访客的界面语言（`en`，或 `app/locales` 中的任意语言，见[翻译](translating.md)）。 |
| `DEFAULT_LANGUAGE` | | `en` | 帖子未注明时的图书语言。新成员也会以该语言和英语作为偏好的图书语言。 |
| `TG_API_ID` / `TG_API_HASH` | Telegram 需要 | – | 来自 my.telegram.org。 |
| `TG_BOT_TOKEN` | Telegram 需要 | – | 来自 @BotFather。 |
| `TG_CHANNEL` | Telegram 需要 | – | `-100…` id（私密）或 `@name`（公开）。多个频道：用逗号分隔；第一个是主频道（[详情](telegram.md#more-than-one-channel)）。 |
| `TG_SOURCE_CHANNEL` | | – | 只读频道，其中的图书会被复制到第一个 `TG_CHANNEL`（[详情](telegram.md#copy-books-from-a-read-only-channel)）。机器人从不在那里发帖。 |
| `TG_CHANNEL_INVITE` | | – | 显示在图书页面和设置中的邀请链接。有多个频道时：每个频道一个，用逗号分隔，顺序与 `TG_CHANNEL` 相同。 |
| `TG_ADMIN_CHAT` | | – | 用于接收通知的你的 Telegram 用户 id。 |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | 用于 *Import from a link* 的 audiobook-dl 程序（已安装在 Docker 镜像中）。留空：关闭该功能。 |
| `IMPORT_TIMEOUT_MIN` | | `180` | 导入的下载在这么多分钟后停止。 |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL，用于 *Import from a link* 中的 Spotify 链接（已安装在 Docker 镜像中）。每位成员用自己 Spotify 应用的密钥导入（保存在 *Logins* 下）；管理员也可以改用 `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET`。 |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | 可选的 YouTube Cookie 文件（Netscape 格式），用于 YouTube 只提供给已登录访客的歌曲。文件存在时使用，仅限管理员（其他成员可以在 *Logins* 下保存自己的）。 |
| `SPOTDL_TIMEOUT_MIN` | | `10` | 一首歌的下载在这么多分钟后停止（并再试一次）。 |
| `MAX_FILE_MB` | | `2000` | 更大的文件不会下载（标记为失败）。 |
| `MAX_EXTRACT_MB` | | `6000` | 解压后会超过此大小的压缩包会被拒绝（防 zip 炸弹）。 |
| `MAX_EXTRACT_FILES` | | `3000` | 条目更多的压缩包会被拒绝。 |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | 查找图书详情的位置，按优先顺序排列。留空则关闭在线查找。管理员也可以在 *管理 → Metadata sources* 中开关来源并调整顺序；在按下 *Use the server setting* 之前，该选择优先于此设置。见下文。 |
| `METADATA_COUNTRY` | | `us` | 搜索其商店的两位字母国家代码（Storytel、Spotify、Apple）。 |
| `BOOKBEAT_MARKET` | | – | BookBeat 对你所在国家市场的命名，例如 `germany` 或 `sweden`。没有它则跳过 BookBeat。 |
| `PREVIEW_SECONDS` | | `30` | 试听片段的长度。 |
| `YOTO_ZIPS` | | `1` | `0` 让机器人不再发布 [Yoto ZIP](telegram.md#yoto-zips)。 |
| `YOTO_MAX_ZIP_MB` | | `1900` | Yoto ZIP 的最大大小；更大的图书会拆分成多个部分。Telegram 机器人最多可上传 2000 MB。 |
| `YOTO_CLIENT_ID` | | – | 你在 [dashboard.yoto.dev](https://dashboard.yoto.dev) 上的应用的客户端 ID。启用 **放到我的 Yoto**；见[下文](#put-on-my-yoto)。 |
| `YOTO_CLIENT_SECRET` | | – | 仅当你的 Yoto 应用有 secret 时需要。使用 PKCE 的应用（常见类型）没有。 |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | 来自 [developer.spotify.com](https://developer.spotify.com/dashboard) 的应用（名称任意，无需重定向 URL），用于把 Spotify 作为[元数据来源](#metadata-sources)。只有应用登录；不会关联任何 Spotify 账号。 |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | 成员浏览器为了 *放到我的 Yoto* 用自己的账号登录 Telegram 时使用的应用 id。你可以在 [my.telegram.org](https://my.telegram.org) 上为此单独创建一个应用。 |
| `YOTO_UPLOAD_ORIGIN` | | Yoto 的上传主机 | 浏览器上传音轨的地址；只有在 Yoto 迁移它时才需要修改（见[下文](#put-on-my-yoto)）。 |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | 信任其 `X-Forwarded-For` 的代理地址（用于按 IP 限流）。设为你的代理的地址/子网；如果应用端口可被访问，切勿设为 `*`。 |
| `DATA_DIR` | | `/data` | 数据库和媒体文件的位置（容器内）。 |
| `DEV_MODE` | | – | `1` 允许在没有 `SECRET_KEY` 的情况下运行。**仅用于开发。** |

## 元数据来源

| 来源 | 适用于 | 备注 |
|---|---|---|
| `storytel` | 多种语言的有声书：朗读者、系列与册数、简介、出版社、ISBN、640 px 封面 | 公开搜索端点，不是官方 API |
| `bookbeat` | 同类数据；第二意见 | 公开搜索端点，每分钟最多 10 次搜索（应用会等待） |
| `spotify` | 以专辑形式出现的儿童音乐和广播剧（歌曲数、年份、640 px 封面）以及有声书（作者、朗读者、简介） | 官方 Web API；需要 `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET`（没有则跳过） |
| `apple` | 儿童音乐专辑（歌曲，含歌曲数、流派和 1000 px 封面）以及 `METADATA_COUNTRY` 中 Apple 商店的有声书 | 官方公开 iTunes Search API，无需密钥；每分钟约 20 次搜索（应用会等待） |
| `librivox` | 免费的公有领域录音 | 官方 API |
| `openlibrary` | 一般图书，以英语为主 | 官方 API |

Storytel 和 BookBeat 的端点就是它们自己的网站在用的端点，可能会在没有通知的情况下变化。某个来源出错时，其他来源仍能工作，导入也永远不会停止。导入时每本书搜索一次，再加上管理员手动进行的搜索。

每个来源（包括上面这些）都是一个 JSON 文件，描述去哪里搜索以及答案中的详情在哪里。应用自带的文件在 [`app/metadata_sources/`](../app/metadata_sources)。

### Muziekweb

Muziekweb 是荷兰的音乐图书馆，收藏有儿歌、故事和广播剧的 CD 及其曲目列表。专辑通过其开放数据查找（data.muziekweb.nl，许可 ODC-By：数据来自 Muziekweb）；曲目列表从专辑页面读取。它出现在 *查找详情*（封面、年份、时长）和 *Get track titles* 中，但从不自行填写图书的详情：同名的 CD 常常是另一个录音版本。只是重复专辑标题的曲目列表会被跳过。

### 修复发生变化的来源

当某个网站改变了返回内容、来源再也找不到东西时，不需要新版本的应用：把来源文件从 `app/metadata_sources/` 复制到 `DATA_DIR/sources/`（文件名相同），在那里修复并重启。`DATA_DIR/sources/` 中的文件总是优先于应用中同名的文件；如果其中有错误，则使用应用自带的文件并记录错误。欢迎提交包含修复的 pull request，让所有人都能用上。

### 添加你自己的来源

只在你所在国家存在的图书馆目录或商店也可以用同样的方式添加：在 JSON 文件 `DATA_DIR/sources/<name>.json` 中描述它，并把 `<name>` 加入 `METADATA_SOURCES`（或在 *管理 → Metadata sources* 中开启）。文件在启动时读取；有错误的文件会被跳过并记录。示例（一个虚构的目录）：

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

- **`name`** 显示在 *查找详情* 中；**`interval`** 是两次请求之间的最少秒数；**`language`** 是结果未注明时该来源图书的语言；**`gives_ages`** 让它成为 *Complete missing details* 询问年龄的来源之一；**`themes_from_text`** 也从标题和简介中的词语提取主题（否则主题来自来源的主题词和标签）；**`requires`** 列出缺少时会跳过该来源的设置（例如 `BOOKBEAT_MARKET`）。
- **`hosts`**：该来源唯一可以连接的主机：`site`（搜索，以及给成员看的链接）、`api`（仅搜索）和 `covers`（图片）。全部通过 https。
- **`search`**：一个请求，或一组结果会合并在一起的请求。
  - `url` 和 `params`。参数可以使用 `{title}`、`{author}`、`{simple_title}`（去掉填充词的标题）、`{norm_title}`（小写、无标点）、`{author_slug}`（第一作者，按网站在地址中书写名字的方式：`annie-m-g-schmidt`）、`{country}` / `{COUNTRY}`（`METADATA_COUNTRY`）和 `{setting:NAME}`（`.env` 中的一个设置；密钥会被拒绝）。最终为空的参数会被省略。对于按作者列出图书的网站，`url` 的路径可以使用除设置以外的同样的值（`https://shop.example.org/author/{author_slug}`）；其中任一为空时跳过该请求。值永远不会进入 `url` 的主机名或查询串：查询值请写在 `params` 中。
  - 什么都没找到时会尝试 `retry_params`；带 `"fallback": true` 的请求只在那之后才尝试；`"if": "author"` 在没有作者时跳过请求。
  - `type` 为 `html` 或 `json`。`items` 把答案切分成结果：HTML 用正则表达式（其第一个分组是一条结果），JSON 用 `results` 这样的路径；`limit` 是使用的结果数量。一个答案中有多种结果时，给出 `results`：一个 `{"items": …, "fields": …}` 列表。
- **`fields`**（文件顶部）：该来源所有请求共享的字段。
- **`details`**（可选）：对排名前 `max` 的结果，读取结果 `url` 处的页面以获取更多字段。设置 `"lazy": true` 时，只对即将使用的匹配读取（Storytel 的标签就是这样工作的）。
- **`tracks`**（可选）：如何列出图书所匹配条目的音轨（剧集、章节、歌曲），供管理区的 *Get track titles* 使用。一个条目列表；使用第一个 `link` 模式与图书链接匹配且返回了音轨的条目。每个条目有 `link`（带有名为 `id` 的分组的正则表达式）、`url` 和 `params`（JSON；可以使用 `{id}`、`{country}` 和 `{COUNTRY}`）、`items`（列表的路径）、`fields`（`title`，以及可选的以秒为单位的 `duration`、`date` 和 `number`），可选的 `next`（下一页地址的路径，位于来源自己的主机上）和 `sort`（`date` 或 `number`）。标题按标题和时长与图书的音轨对应，从不按顺序对应：

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **字段**：`id`、`title`、`author`、`narrator`、`description`、`series`、`series_part`、`publisher`、`isbn`、`language`（代码、语言名称或 MARC 代码）、`year`、`cover_url`、`url`、`category`、`tracks`、`duration`（秒），以及 `age_groups` 和 `subjects`（列表：`2-4` 这样的年龄，以及会变成主题、分类和年龄的主题词或标签）。一个字段可以是
  - 正则表达式（HTML；第一个分组，或整个匹配），
  - 路径（JSON）：`name`、`authors[].name`、`people[role=author].name`（仅限 `role` 等于或包含 `author` 的列表项），
  - `{"after_label": "Age"}`（HTML）：页面上该标签之后、直到 `labels` 中下一个标签之前的文本行；标签列表会全部读取，
  - 或者以上这些的列表：使用第一个找到内容的。

  写成对象的字段还可以有：`pattern`（只保留匹配的部分；有分组时取第一个分组）、`before`（在某个字符处截断）、`replace`（`[pattern, replacement]` 列表）、`format`（`"https://example.org{}"`，对象则用 `"{first_name} {last_name}"`）、`join`（`true` 表示 `", "`，或一个分隔符）、`limit`（前几个值）、`single`（仅当恰好有一个值时）、`largest` + `take`（取某个键值最大的对象，再取它的某个键：最大的图片）、`divide`（毫秒换算为秒）和 `json`（文本是一个 JSON 列表）。
- **`auth`**（可选）用于需要密钥的 API：`{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`；密钥和 secret 从这些设置中读取，从不从文件中读取。

[`app/metadata_sources/`](../app/metadata_sources) 中的文件展示了每个选项的用法，一些国家的现成文件在 [`examples/sources/`](../examples/sources) 中。年龄、主题和分类对所有来源都以同样的方式推导。添加网站前请阅读其条款，并让 `interval` 保持友好。

## Yoto 图标包

Yoto ZIP 的音轨图标来自 Yoto 的公开图标库（约 500 个动物、交通工具、月亮等像素图标）。服务器不需要 Yoto 账号：你在任意一台电脑上下载一次图标包，然后复制到数据目录。

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

没有图标包时，每条音轨都使用像素数字。这些图标属于 Yoto；它们只用于你自己的 Yoto 卡片的 ZIP 中。

## 放到我的 Yoto

设置 `YOTO_CLIENT_ID` 后，成员可以连接**自己的** Yoto 账号（设置 → Yoto，或图书页面上的按钮），点一下就能把书放上去，无需浏览器扩展。**服务器从不下载或处理音频**，哪怕是临时的：

- 第一次使用时，成员**在自己的浏览器中、用自己的账号**登录 Telegram（手机号、验证码，以及两步验证密码，如果有的话）。浏览器直接与 Telegram 通信；会话只保存在该浏览器中（IndexedDB），从不到达服务器。*Sign out of Telegram on this device* 会结束会话。
- 点击 **放到我的 Yoto** 时，浏览器从频道中分块读取该书的 Yoto ZIP（如果帖子本身就是 ZIP 或单个音频文件，则读取帖子本身），并把每条音轨直接上传到 Yoto。成员必须在频道中；不在时页面会提示。没有 Yoto ZIP 的 RAR 和 7z 帖子无法在浏览器中读取。
- 成员也可以改为选择保存在自己设备上的 Yoto ZIP 或音频文件。

浏览器客户端是 [mtcute](https://github.com/mtcute/mtcute)（MIT），由 `tools/tg-client/build.sh` 打包到 `app/static/vendor/` 中；只有当有人点按按钮时才会加载。它只向 Yoto 请求一次性上传地址，然后上传封面和每条音轨的图标，并创建 *Make Your Own* 卡片。超过 100 条音轨的图书会变成多张卡片。成员在 Yoto 应用中把这张卡片关联到一张空白 Yoto 卡片。进度显示在图书页面上，完成后成员会收到通知。

此时页面的 Content-Security-Policy 允许浏览器连接 Yoto 的上传地址（`YOTO_UPLOAD_ORIGIN`，默认 `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`）和 Telegram 的 Web 服务器（`wss://*.web.telegram.org`），外加 WebAssembly（`'wasm-unsafe-eval'`，用于 Telegram 的加密），除此之外一概不允许。如果 Yoto 将来迁移该地址，上传会失败，日志中出现“Yoto gave an unexpected upload address”；此时请把 `YOTO_UPLOAD_ORIGIN` 设为新地址。

1. 登录 [dashboard.yoto.dev](https://dashboard.yoto.dev) 并创建一个应用（或使用已有的）。
2. 添加 `https://<your SITE_URL>/yoto/callback` 作为 **Allowed Callback URL**。
3. 把它的客户端 ID 写入 `.env` 的 `YOTO_CLIENT_ID`，然后重启。

成员在 Yoto 本身登录（带 PKCE 的 OAuth）；图书馆从不接触他们的 Yoto 密码。它只请求 `user:content:manage offline_access`，用从 `SECRET_KEY` 派生的密钥加密保存令牌（修改 `SECRET_KEY` 意味着所有人都要重新连接），并且只把令牌用于该成员自己的卡片；令牌从不到达浏览器。*Disconnect Yoto* 会删除它们。每位成员同时最多可以有三本书在传送中；浏览器没有完成的上传会在 6 小时后放弃。

音轨图标：编辑或管理员为该音轨选择的图标（在图书的音轨列表中点按图标；贡献者可以为自己添加的书这样做：选择 Yoto 图标库中的图标，或自己的图片）；否则，在安装了图标包时，使用 Yoto 公开图标库中匹配的图标（无需上传）；否则使用网站为该音轨显示的图标；否则使用像素数字。每个自定义图标对每位成员只上传一次。

**一张卡片放多本书（My cards）。** 成员可以把多本书放到一张卡片上：整个系列（系列页面上的 *Make one Yoto card of this series*），或几个短故事（图书页面上的 *Add to a card with more books*）。每本书成为一个包含其音轨的章节，因此播放器的跳过按钮会跳到下一本书。成员也可以选择一本书中的部分音轨（*Or choose tracks*），例如一张专辑里的几首歌：每条选中的音轨成为一个独立章节，只有选中的音轨会放到成员的 Yoto 上。卡片的说明会列出其中的书和选中的音轨。不会重复上传任何内容（卡片页面会在上传前逐条音轨询问服务器还缺什么）。Yoto 没有说明不在任何卡片上的上传内容会保留多久，因此在把卡片放到 Yoto 之前，服务器会询问 Yoto（每条音轨每天最多一次）所用的音轨是否还在；已经消失的音轨会先重新上传：卡片会复用 *放到我的 Yoto* 留在成员账号中的音轨。尚未在成员 Yoto 上的书，会在成员把卡片放到 Yoto 时先由其浏览器用其自己的 Telegram 账号放上去（不为该书单独创建卡片）；如果浏览器中没有 Telegram，成员需要先从该书自己的页面把它放到 Yoto。Yoto 每张卡片最多允许 100 条音轨。修改卡片（顺序、图书、封面）后按 *更新我 Yoto 上的卡片* 会更新同一张卡片。删除卡片时会询问是否也从成员的 Yoto 账号中删除（默认勾选）；已上传的音轨仍保留在账号中，新卡片可以再次使用它们。

有人修改音轨图标后，成员通过 *放到我的 Yoto* 创建的卡片会在最后一次修改一分钟后带着新图标重新发送到 Yoto。只有图标会变化；音频仍留在 Yoto 上。这也会覆盖成员在 Yoto 应用中对该卡片所做的修改（标题、顺序）。用 Yoto ZIP 和 MYO Magic 扩展创建的卡片无法触及：这些成员需要重新导入 ZIP（管理员可以用 *重新生成 Yoto ZIP* 重建它）。

## 数据目录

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

属主为 uid/gid `10001`，权限 `700`。
