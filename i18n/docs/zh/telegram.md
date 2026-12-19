# 设置 Telegram

Story Shelf 通过一个**机器人**读取一个或多个 Telegram 频道。机器人只会在频道里发一种消息：为每本有声书发一个 **Yoto ZIP**，作为对原帖的回复（见 [Yoto ZIP](#yoto-zips)）。它从不编辑或删除别人的帖子。需要四个值：`TG_API_ID`、`TG_API_HASH`、`TG_BOT_TOKEN` 和 `TG_CHANNEL`。

> 为什么既要 API 密钥*又*要机器人？普通的 Bot API 无法下载超过 20 MB 的文件。Story Shelf 用机器人登录来使用 Telegram 的 MTProto 协议（通过 Telethon），可以处理最大 2 GB 的文件。MTProto 需要应用 id/hash，但登录的是机器人，而不是你的个人账号。

## 1. API id 和 hash

1. 打开 <https://my.telegram.org>，用你的手机号登录。
2. 打开 **API development tools** 并创建一个应用（名称随意，例如“Story Shelf”；平台选“Other”）。
3. 复制 **App api_id** → `TG_API_ID`，**App api_hash** → `TG_API_HASH`。

请像对待密码一样对待 hash。它与你的 Telegram 账号绑定。

## 2. 创建机器人

1. 在 Telegram 中打开 **@BotFather**，发送 `/newbot`。
2. 选择名称和用户名（必须以 `bot` 结尾）。
3. 复制令牌 → `TG_BOT_TOKEN`。
4. 推荐的加固设置，同样在 @BotFather 中：
   - `/setjoingroups` → **Disable**，这样没人能把你的机器人拉进其他群组
   - `/setprivacy` → **Enable**

## 3. 创建频道

1. 新建频道 → 选择名称 → **私密**。
2. 频道设置：
   - **消息署名：关闭。** 这样帖子下面不会显示你的名字。
   - **限制保存内容：关闭。** 否则成员无法下载。
   - 创建一个**邀请链接**（邀请链接 → 创建）。如需更多控制，可以创建需要管理员批准的链接（“Request admin approval”）。把它填到 `TG_CHANNEL_INVITE`。
3. **把机器人添加为管理员**：频道 → 管理员 → 添加管理员 → 搜索你的机器人。只给它以下权限，其他全部关闭：
   - **发布消息**，用于 Yoto ZIP。没有这个权限一切仍能运行，但不会生成 Yoto ZIP（图书会在 *管理 → 图书* 中显示错误）。
   - **通过链接邀请用户**，让成员能自己加入（见下文 *成员与频道*）。
   - **封禁用户**，这样你在图书馆中删除或屏蔽的人也会被移出频道。

   让 *编辑他人消息* 和 *删除他人消息* 保持**关闭**：机器人仍然可以删除自己的帖子，除此之外什么都不能做。机器人只有在是管理员时才能收到频道帖子。缺少权限时，*管理 → 频道* 会发出警告。

### 成员与频道

连接了 Telegram 的成员（*设置 → Notifications → Connect Telegram*，点一下打开机器人的链接）会被机器人通过其 Telegram 账号识别。没有人需要输入 Telegram 用户名。

- 机器人随后会为每个图书馆频道给他发一个**个人邀请链接**。链接会发出加入申请，而机器人因为认识这个账号，会**立即放行**。其他人的申请仍和以前一样等你处理。
- 当你在 *管理 → 成员* 中**屏蔽**、**删除**或**拒绝**某人，或对方删除自己的账号时，机器人会把他移出所有图书馆频道，并作废他的个人邀请链接。他在那里仍处于封禁状态，所以旧链接无法让他回来；解除屏蔽或再次批准会解除封禁并发送新的邀请。
- 不通过机器人加入的成员（使用通用链接 `TG_CHANNEL_INVITE`）也没问题，但图书馆不知道哪个 Telegram 账号是他的：成员页面会说明这一点，需要你自己把他移出频道。请这些成员在 *设置* 中连接 Telegram；等所有人都连接后，你就可以在 Telegram 中撤销通用链接。

## 4. 找到频道 id

最简单的方法：把频道里的任意一条帖子转发给 **@userinfobot** 或 **@RawDataBot**。它会显示一个类似 `-1001234567890` 的 id。把它填到 `TG_CHANNEL`。

公开频道也可以改用 `@channelname`。

### 多个频道

用逗号分隔列出多个频道。邀请链接按相同顺序填写（没有链接的频道对应位置留空）：

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- 在**每个**频道都完成第 2–3 步：机器人必须是每个频道的管理员。机器人无法打开的频道会被跳过，并在 *管理 → 频道* 中列出；其他频道照常工作。
- 所有频道汇入同一个图书馆。同一个文件发在两个频道中只导入一次（第二个帖子是*已跳过的重复项*）。
- Yoto ZIP 会发在图书所来自的频道，*在 Telegram 中打开* 也链接到那里。成员需要加入该频道才能打开帖子；*设置* 中显示所有邀请链接。
- 第一个频道是主频道：1.4 版之前导入的图书属于它，所以请把现有频道放在第一位。

### 从只读频道复制图书

如果你已经在自己的频道里存放有声书，并希望机器人不去碰它，就把它写到 `TG_SOURCE_CHANNEL`（多个用逗号分隔）：

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- 机器人在源频道中**从不发布、编辑或删除任何内容**。它把那里的每条图书帖子（文件、说明文字和封面照片）作为普通帖子复制到第一个 `TG_CHANNEL`，不带 *转发自* 标头，因此成员永远看不到源频道。副本像其他帖子一样被导入，并在那里获得自己的 Yoto ZIP。
- 启动时，机器人会复制源频道中已有的每本书（从最早的开始，每本一次，间隔几秒以免超出 Telegram 的限制），之后在新帖子到达时复制。在源频道中编辑说明文字会更新副本。在源频道中删除帖子**不会**删除副本。
- 只复制有声书和图书文件（连同所属的封面照片），不复制聊天消息或其他照片。文件按引用重新发送，所以复制时不会下载任何内容，也没有大小限制。
- 只使用你有权与成员分享其文件的频道：源频道中的所有内容都会进入图书馆频道。
- 把机器人以管理员身份加入源频道（机器人只有作为管理员才能看到频道帖子）。它在那里**不需要任何权限**：全部关闭。

### 从无法添加机器人的频道一次性复制

如果你只是某个频道的成员（机器人无法加入），`tools/copy_channel.py` 可以用**你自己的账号**、在你自己的电脑上，把该频道的图书帖子一次性复制到你的图书馆频道：

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

它会询问 `TG_API_ID`/`TG_API_HASH`（或从环境变量读取）、你的手机号和登录验证码。登录只保存在内存中，脚本结束时即终止；服务器上不保存任何内容。再次运行只会复制新帖子。只复制你有权与成员分享的内容。

## 5. 通知（可选）

要在有新的访问申请和反馈时收到消息：
1. 给 **@userinfobot** 发任意消息，查看你自己的用户 id → `TG_ADMIN_CHAT`。
2. 打开*你的*机器人并按一次 **Start**，否则机器人无权给你发消息。
3. 在 **管理 → 频道 → 发送测试通知** 中测试。

### 成员通知

成员可以在 *设置 → Notifications* 中连接 Telegram：他们会收到一个指向你的机器人的一次性链接，按下 **Start**，此后机器人就会给他们发送通知（所关注系列和作者的新书、他们请求的进展、已放到他们 Yoto 上的书）。在机器人中发送 `/stop` 即可关闭。机器人只回应 `/start` 和 `/stop`；它不读取其他任何私信。

## 6. 重启并检查

重启容器。**管理 → 频道** 应显示 *已连接*，频道中已有的每个文件都会被导入。大频道可能需要一段时间：每个文件会下载一次以读取音轨并生成试听，然后再删除。

Telegram 登录会话保存在 `data/telegram.session`。请妥善保管，因为它相当于机器人的登录凭据。

---

## 发布图书

把文件上传到频道，或在网站上使用 **管理 → Upload a book**：机器人会替你发布（见[管理员指南](admin-guide.md#upload-a-book)）。

| 内容 | 结果 |
|---|---|
| 含 MP3/M4A/… 音轨的 ZIP / 7Z / RAR | 从文件生成音轨列表（自然排序），封面取自嵌入图片或压缩包中的图片 |
| 单个 MP3 / M4B / M4A | 文件中的章节（如果有），嵌入的封面 |
| 含音轨**和** PDF/EPUB 的 ZIP | 类型 *音频 + 图书* |
| 仅 PDF / EPUB | 类型 *图书* |

**封面**：在文件*之前*、同一相册中发一张照片，或作为对文件的*回复*发送。没有照片时，应用会使用某个[元数据来源](configuration.md#metadata-sources)中可靠匹配结果的封面，再其次是嵌入的封面或压缩包中的图片。

**书名和作者**来自文件名 `Author - Title.zip` 和音频标签。当匹配可靠时，朗读者、简介、系列、出版社、ISBN 和分类会从元数据来源补全（见[配置](configuration.md#metadata-sources)）。可以用说明文字覆盖任何内容：

```
Title: The Little Lighthouse
Author: Mara Holt
Narrator: Sam Reed
Age: 3-5
Category: picture books
Language: en
Series: Harbour Tales
Part: 1

A small lighthouse keeps the harbour safe through a stormy night…
```

当某种语言有[词表](translating.md#word-lists)（其 `caption_keys`）时，该语言的键名也能使用。`Themes: dinosaurs, space` 用于设置主题；词表中的主题词也会被识别。话题标签是一种快捷方式：`#en #fr` 表示语言，`#3-5` 表示年龄，`#bedtime #animals …` 表示分类和主题，`#podcast` 表示类型。其他文字都会成为简介。

没有说明文字时，年龄取自元数据来源（Storytel 的“3 到 6 岁”标签）或简介（“4 岁起”“6-8 岁”），系列取自来源或书名（“Moon Fox 3 - …”“… (Harbour Tales #2)”，或图书馆中已有的系列），主题取自来源的标签和书名。

**同一本书发两次**也没关系：完全相同的副本会被自动跳过（见[管理员指南](admin-guide.md#duplicates)）。

**之后编辑说明文字**会自动更新图书馆。**删除帖子**会隐藏图书（*管理 → 维护* 可以清理这些）。

分类：adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## Yoto ZIP

对于有 Yoto 播放器的家庭，每本有声书还会以 **Yoto ZIP** 的形式提供：一个可由免费浏览器扩展 [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) 一次导入的压缩包（在 my.yotoplay.com 上：*Make Your Own → Import Playlist*）。处理完一个帖子后，机器人会用这个 ZIP 回复它。成员随后会在图书页面看到 **下载 Yoto 版**，原始文件仍然在旁边可用。

ZIP 中的内容：

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **图标**：标题明确提到某样东西的音轨（龙、月亮、火车……，用英语，或在书的语言有[词表](translating.md#word-lists)时用该语言）会从 Yoto 的公开图标库中获得对应的图标；其他音轨则获得像素数字。图标库是放在 `DATA_DIR/yoto-icons` 中的可选包（见[配置](configuration.md#yoto-icon-pack)）；没有它时，所有音轨都使用数字。
- **单个长文件**（例如 M4B）会按章节切分；没有章节时，切成大约一小时一段。
- **超过 100 条音轨**（Yoto 卡片的上限）或大于 `YOTO_MAX_ZIP_MB`：图书会拆成多个 ZIP，*第 1 部分，共 2 部分*，依此类推。
- **已经是合格的 Yoto ZIP？** 如果上传的 ZIP 已为每条音轨配好编号图标并带有封面，就不会重新打包：*下载 Yoto 版* 指向原始帖子。
- 音频变更（帖子中有新文件）时会生成新的 ZIP 并删除旧的。*管理 → 图书 → 重新生成 Yoto ZIP* 可以手动执行，也可以批量执行；概览会显示哪些图书还没有 ZIP。
- 机器人自己的帖子永远不会被当作图书导入。
