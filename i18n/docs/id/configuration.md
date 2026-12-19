# Konfigurasi

Semua pengaturan adalah variabel lingkungan, biasanya di `.env` (lihat `.env.example`). Mulai ulang kontainer setelah mengubahnya.

| Variabel | Wajib | Bawaan | Deskripsi |
|---|---|---|---|
| `SITE_URL` | ya | – | URL publik termasuk `https://`. Mengaktifkan cookie aman dan HSTS, dan dipakai di tautan notifikasi. |
| `SECRET_KEY` | ya | – | ≥ 32 karakter acak (`openssl rand -hex 32`). Menandatangani cookie sesi. Mengubahnya membuat semua orang keluar. Aplikasi tidak mau berjalan tanpanya. |
| `SETUP_TOKEN` | pertama kali | – | Token sekali pakai untuk `/setup`. Hapus setelah admin pertama ada. |
| `SITE_NAME` | | `Story Shelf` | Nama yang tampil di mana-mana dan di aplikasi yang terpasang. |
| `SITE_TAGLINE` | | – | Baris di bawah nama pada halaman masuk. |
| `DEFAULT_UI_LANG` | | `en` | Bahasa antarmuka untuk pengunjung yang belum memilih dan browsernya tidak meminta satu pun bahasa yang tersedia (`en`, atau bahasa apa pun di `app/locales`, lihat [menerjemahkan](translating.md)). |
| `DEFAULT_LANGUAGE` | | `en` | Bahasa buku bila postingan tidak menyebutkannya. Anggota baru juga mulai dengan bahasa ini dan bahasa Inggris sebagai bahasa buku pilihan. |
| `TG_API_ID` / `TG_API_HASH` | untuk Telegram | – | Dari my.telegram.org. |
| `TG_BOT_TOKEN` | untuk Telegram | – | Dari @BotFather. |
| `TG_CHANNEL` | untuk Telegram | – | Id `-100…` (pribadi) atau `@name` (publik). Beberapa kanal: pisahkan dengan koma; yang pertama adalah kanal utama ([detail](telegram.md#more-than-one-channel)). |
| `TG_SOURCE_CHANNEL` | | – | Kanal hanya-baca yang bukunya disalin ke `TG_CHANNEL` pertama ([detail](telegram.md#copy-books-from-a-read-only-channel)). Bot tidak pernah memposting di sana. |
| `TG_CHANNEL_INVITE` | | – | Tautan undangan yang tampil di halaman buku dan di Pengaturan. Dengan beberapa kanal: satu per kanal, dipisahkan koma, dalam urutan yang sama dengan `TG_CHANNEL`. |
| `TG_ADMIN_CHAT` | | – | Id pengguna Telegram Anda untuk notifikasi. |
| `AUDIOBOOK_DL` | | `/opt/audiobook-dl/bin/audiobook-dl` | Program audiobook-dl untuk *Import from a link* (terpasang di image Docker). Kosong: fiturnya mati. |
| `IMPORT_TIMEOUT_MIN` | | `180` | Unduhan sebuah impor dihentikan setelah sekian menit. |
| `SPOTDL` | | `/opt/spotdl/bin/spotdl` | spotDL, untuk tautan Spotify di *Import from a link* (terpasang di image Docker). Setiap anggota mengimpor dengan kunci aplikasi Spotify miliknya sendiri (disimpan di *Logins*); admin bisa memakai `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` sebagai gantinya. |
| `SPOTDL_COOKIES` | | `<DATA_DIR>/spotdl-cookies.txt` | Berkas cookie YouTube opsional (format Netscape) untuk lagu yang hanya diberikan YouTube kepada pengunjung yang sudah masuk. Dipakai bila berkasnya ada, hanya untuk admin (anggota lain bisa menyimpan miliknya di *Logins*). |
| `SPOTDL_TIMEOUT_MIN` | | `10` | Unduhan sebuah lagu dihentikan setelah sekian menit (dan dicoba sekali lagi). |
| `MAX_FILE_MB` | | `2000` | File yang lebih besar tidak diunduh (ditandai gagal). |
| `MAX_EXTRACT_MB` | | `6000` | Arsip yang akan terurai lebih besar dari ini ditolak (perlindungan terhadap bom zip). |
| `MAX_EXTRACT_FILES` | | `3000` | Arsip dengan entri lebih banyak ditolak. |
| `METADATA_SOURCES` | | `storytel,bookbeat,spotify,apple,muziekweb,librivox,openlibrary` | Tempat detail buku dicari, menurut urutan pilihan. Kosongkan untuk mematikan pencarian daring. Admin juga bisa menyalakan dan mematikan sumber serta mengubah urutannya di *Admin → Metadata sources*; pilihan itu lalu menang atas pengaturan ini sampai *Use the server setting* ditekan. Lihat di bawah. |
| `METADATA_COUNTRY` | | `us` | Kode negara dua huruf yang tokonya dicari (Storytel, Spotify, Apple). |
| `BOOKBEAT_MARKET` | | – | Nama yang dipakai BookBeat untuk pasar di negara Anda, seperti `germany` atau `sweden`. Tanpa ini BookBeat dilewati. |
| `PREVIEW_SECONDS` | | `30` | Panjang cuplikan. |
| `YOTO_ZIPS` | | `1` | `0` menghentikan bot memposting [ZIP Yoto](telegram.md#yoto-zips). |
| `YOTO_MAX_ZIP_MB` | | `1900` | ZIP Yoto terbesar; buku yang lebih besar dibagi menjadi beberapa bagian. Bot Telegram bisa mengunggah paling banyak 2000 MB. |
| `YOTO_CLIENT_ID` | | – | Client ID aplikasi Anda di [dashboard.yoto.dev](https://dashboard.yoto.dev). Menyalakan **Masukkan ke Yoto saya**; lihat [di bawah](#put-on-my-yoto). |
| `YOTO_CLIENT_SECRET` | | – | Hanya jika aplikasi Yoto Anda punya secret. Aplikasi yang memakai PKCE (jenis yang umum) tidak punya. |
| `SPOTIFY_CLIENT_ID` / `SPOTIFY_CLIENT_SECRET` | | – | Aplikasi dari [developer.spotify.com](https://developer.spotify.com/dashboard) (nama apa saja, tanpa URL pengalihan) untuk memakai Spotify sebagai [sumber metadata](#metadata-sources). Hanya aplikasi yang masuk; tidak ada akun Spotify yang ditautkan. |
| `TG_WEB_API_ID` / `TG_WEB_API_HASH` | | `TG_API_ID` / `TG_API_HASH` | Id aplikasi yang dipakai browser anggota untuk masuk ke Telegram dengan akun mereka sendiri untuk *Masukkan ke Yoto saya*. Anda bisa membuat aplikasi terpisah untuk itu di [my.telegram.org](https://my.telegram.org). |
| `YOTO_UPLOAD_ORIGIN` | | host unggahan Yoto | Tujuan browser mengunggah trek; ubah hanya jika Yoto memindahkannya (lihat [di bawah](#put-on-my-yoto)). |
| `FORWARDED_ALLOW_IPS` | | `127.0.0.1` | Alamat proxy yang `X-Forwarded-For`-nya dipercaya (untuk pembatasan laju per IP). Isi dengan alamat/subnet proxy Anda, jangan pernah `*` jika port aplikasi bisa dijangkau. |
| `DATA_DIR` | | `/data` | Tempat database dan media berada (di dalam kontainer). |
| `DEV_MODE` | | – | `1` memungkinkan berjalan tanpa `SECRET_KEY`. **Hanya untuk pengembangan.** |

## Sumber metadata

| Sumber | Cocok untuk | Catatan |
|---|---|---|
| `storytel` | Buku audio dalam banyak bahasa: narator, seri dan nomor, deskripsi, penerbit, ISBN, sampul 640 px | Endpoint pencarian publik, bukan API resmi |
| `bookbeat` | Jenis data yang sama; pendapat kedua | Endpoint pencarian publik, maks. 10 pencarian per menit (aplikasi menunggu) |
| `spotify` | Musik anak dan sandiwara audio sebagai album (jumlah lagu, tahun, sampul 640 px) dan buku audio (penulis, narator, deskripsi) | Web API resmi; perlu `SPOTIFY_CLIENT_ID`/`SPOTIFY_CLIENT_SECRET` (dilewati tanpa itu) |
| `apple` | Album musik anak (lagu, dengan jumlah lagu, genre, dan sampul 1000 px) dan buku audio dari toko Apple di `METADATA_COUNTRY` | iTunes Search API publik resmi, tanpa kunci; sekitar 20 pencarian per menit (aplikasi menunggu) |
| `librivox` | Rekaman gratis dari domain publik | API resmi |
| `openlibrary` | Buku secara umum, kebanyakan berbahasa Inggris | API resmi |

Endpoint Storytel dan BookBeat adalah yang dipakai situs mereka sendiri. Endpoint itu bisa berubah tanpa pemberitahuan. Saat satu sumber gagal, yang lain tetap berjalan dan impor tidak pernah berhenti. Saat impor dilakukan satu pencarian per buku, ditambah apa pun yang dicari admin secara manual.

Setiap sumber, termasuk yang di atas, adalah berkas JSON yang menjelaskan tempat mencari dan letak detail di dalam jawabannya. Berkas milik aplikasi sendiri ada di [`app/metadata_sources/`](../app/metadata_sources).

### Muziekweb

Muziekweb, perpustakaan musik Belanda, punya CD lagu anak, cerita, dan sandiwara audio beserta daftar treknya. Album ditemukan lewat data terbukanya (data.muziekweb.nl, lisensi ODC-By: datanya berasal dari Muziekweb); daftar trek dibaca dari halaman album. Sumber ini ditawarkan di *Cari detail* (sampul, tahun, durasi) dan *Get track titles*, tetapi tidak pernah mengisi detail buku dengan sendirinya: CD dengan judul yang sama sering merupakan rekaman lain. Daftar trek yang hanya mengulang judul album dilewati.

### Memperbaiki sumber yang berubah

Ketika sebuah situs mengubah jawabannya dan sumber tidak lagi menemukan apa-apa, Anda tidak perlu versi baru aplikasi: salin berkas sumber dari `app/metadata_sources/` ke `DATA_DIR/sources/` (nama berkas sama), perbaiki di sana, lalu mulai ulang. Berkas di `DATA_DIR/sources/` selalu menang atas berkas aplikasi dengan nama yang sama; jika ada kesalahan, berkas milik aplikasi yang dipakai dan kesalahannya dicatat di log. Pull request berisi perbaikannya sangat diterima, agar semua orang mendapatkannya.

### Menambahkan sumber sendiri

Katalog perpustakaan atau toko yang hanya ada di negara Anda bisa ditambahkan dengan cara yang sama: jelaskan dalam berkas JSON `DATA_DIR/sources/<name>.json` dan tambahkan `<name>` ke `METADATA_SOURCES` (atau nyalakan di *Admin → Metadata sources*). Berkas dibaca saat mulai; berkas yang mengandung kesalahan dilewati dan dicatat di log. Contoh (katalog rekaan):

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

- **`name`** tampil di *Cari detail*; **`interval`** adalah jumlah detik minimum di antara dua permintaan; **`language`** adalah bahasa bukunya bila hasil tidak menyebutkannya; **`gives_ages`** menjadikannya salah satu sumber yang ditanyai usia oleh *Complete missing details*; **`themes_from_text`** juga mengambil tema dari kata-kata di judul dan deskripsi (jika tidak, tema berasal dari subjek dan tag sumber); **`requires`** mencantumkan pengaturan (seperti `BOOKBEAT_MARKET`) yang tanpanya sumber dilewati.
- **`hosts`**: satu-satunya host yang boleh dihubungi sumber: `site` (pencarian, dan tautan yang dilihat anggota), `api` (hanya pencarian), dan `covers` (gambar). Semuanya lewat https.
- **`search`**: satu permintaan, atau daftar permintaan yang hasilnya digabungkan.
  - `url` dan `params`. Parameter bisa memakai `{title}`, `{author}`, `{simple_title}` (judul tanpa kata pengisi), `{norm_title}` (huruf kecil, tanpa tanda baca), `{author_slug}` (penulis pertama seperti situs menulis nama di alamat: `annie-m-g-schmidt`), `{country}` / `{COUNTRY}` (`METADATA_COUNTRY`), dan `{setting:NAME}` (pengaturan dari `.env`; rahasia ditolak). Parameter yang akhirnya kosong dihilangkan. Path `url` boleh memakai nilai yang sama kecuali pengaturan, untuk situs yang mencantumkan buku per penulis (`https://shop.example.org/author/{author_slug}`); permintaan dilewati jika salah satunya kosong. Nilai tidak pernah masuk ke nama host atau query `url`: taruh nilai query di `params`.
  - `retry_params` dicoba bila tidak ada yang ditemukan; permintaan dengan `"fallback": true` baru setelah itu; `"if": "author"` melewati permintaan bila tidak ada penulis.
  - `type` adalah `html` atau `json`. `items` memotong jawaban menjadi hasil: ekspresi reguler (grup pertamanya adalah satu hasil) untuk HTML, path seperti `results` untuk JSON; `limit` adalah berapa hasil yang dipakai. Dengan beberapa jenis hasil dalam satu jawaban, berikan `results`: daftar `{"items": …, "fields": …}`.
- **`fields`** (di bagian atas berkas): field yang dipakai bersama oleh semua permintaan sumber.
- **`details`** (opsional): untuk `max` hasil terbaik, halaman di `url` hasil dibaca untuk field tambahan. Dengan `"lazy": true` halaman itu hanya dibaca untuk kecocokan yang akan segera dipakai (tag Storytel bekerja seperti ini).
- **`tracks`** (opsional): cara mendaftar trek (episode, bab, lagu) dari item yang dicocokkan dengan sebuah buku, untuk *Get track titles* di area admin. Daftar entri; yang dipakai adalah entri pertama yang pola `link`-nya cocok dengan tautan buku dan yang mengembalikan trek. Setiap entri punya `link` (ekspresi reguler dengan grup bernama `id`), `url` dan `params` (JSON; boleh memakai `{id}`, `{country}`, dan `{COUNTRY}`), `items` (path ke daftar), `fields` (`title`, dan opsional `duration` dalam detik, `date`, dan `number`), opsional `next` (path ke alamat halaman berikutnya, di host milik sumber sendiri) dan `sort` (`date` atau `number`). Judul dicocokkan dengan trek buku berdasarkan judul dan durasi, tidak pernah berdasarkan urutan:

  ```json
  "tracks": [{"link": "podcasts\\.example\\.org/show/(?P<id>\\d+)", "url": "https://api.example.org/shows/{id}/episodes",
              "items": "episodes", "next": "next", "sort": "date",
              "fields": {"title": "name", "duration": {"path": "length_ms", "divide": 1000}, "date": "published"}}]
  ```
- **Field**: `id`, `title`, `author`, `narrator`, `description`, `series`, `series_part`, `publisher`, `isbn`, `language` (kode, nama bahasa, atau kode MARC), `year`, `cover_url`, `url`, `category`, `tracks`, `duration` (detik), ditambah `age_groups` dan `subjects` (daftar: usia seperti `2-4`, dan subjek atau tag yang menjadi tema, kategori, dan usia). Sebuah field adalah
  - ekspresi reguler (HTML; grup pertama, atau seluruh kecocokan),
  - path (JSON): `name`, `authors[].name`, `people[role=author].name` (hanya item daftar yang `role`-nya sama dengan, atau mengandung, `author`),
  - `{"after_label": "Age"}` (HTML): baris teks setelah label itu di halaman, sampai label berikutnya dari `labels`; daftar label membaca semuanya,
  - atau daftar dari ini: yang pertama menemukan sesuatu yang dipakai.

  Field yang ditulis sebagai objek juga bisa punya: `pattern` (simpan hanya yang cocok; grup pertamanya jika ada), `before` (potong pada sebuah karakter), `replace` (daftar `[pattern, replacement]`), `format` (`"https://example.org{}"`, atau `"{first_name} {last_name}"` untuk objek), `join` (`true` untuk `", "`, atau pemisah), `limit` (beberapa nilai pertama), `single` (hanya bila ada tepat satu nilai), `largest` + `take` (objek dengan nilai terbesar dari sebuah kunci, lalu salah satu kuncinya: gambar terbesar), `divide` (milidetik ke detik), dan `json` (teksnya adalah daftar JSON).
- **`auth`** (opsional) untuk API yang perlu kunci: `{"type": "client_credentials", "token_url": "https://…", "id_env": "EXAMPLE_ID", "secret_env": "EXAMPLE_SECRET"}`; kunci dan secret dibaca dari pengaturan itu, tidak pernah dari berkas.

Berkas di [`app/metadata_sources/`](../app/metadata_sources) menunjukkan setiap opsi yang dipakai, dan berkas siap pakai untuk beberapa negara ada di [`examples/sources/`](../examples/sources). Usia, tema, dan kategori diturunkan dengan cara yang sama untuk setiap sumber. Baca ketentuan sebuah situs sebelum menambahkannya, dan jaga `interval` tetap ramah.

## Paket ikon Yoto

Ikon trek untuk ZIP Yoto berasal dari perpustakaan ikon publik Yoto (sekitar 500 ikon piksel hewan, kendaraan, bulan…). Server tidak memerlukan akun Yoto: Anda mengunduh paket itu sekali di komputer mana saja lalu menyalinnya ke direktori data.

```bash
# any Yoto API access token, e.g. from a Yoto MYO tool you already use; it is not stored
YOTO_TOKEN=… python tools/fetch_yoto_icons.py ./yoto-icons
scp -r yoto-icons server:/opt/story-shelf/data/      # → DATA_DIR/yoto-icons/index.json + *.png
```

Tanpa paket itu, setiap trek mendapat angka piksel. Ikon-ikon itu milik Yoto; ikon hanya dipakai di dalam ZIP untuk kartu Yoto Anda sendiri.

## Masukkan ke Yoto saya

Dengan `YOTO_CLIENT_ID` diisi, anggota bisa menghubungkan akun Yoto **mereka sendiri** (Pengaturan → Yoto, atau tombol di halaman buku) dan memasukkan buku ke sana dengan satu ketukan, tanpa ekstensi browser. **Server tidak pernah mengunduh atau menangani audio**, bahkan sementara pun tidak:

- Pertama kali, anggota masuk ke Telegram **di browsernya, dengan akunnya sendiri** (nomor telepon, kode, dan kata sandi verifikasi dua langkah jika ada). Browser berbicara langsung dengan Telegram; sesinya hanya disimpan di browser itu (IndexedDB) dan tidak pernah sampai ke server. *Sign out of Telegram on this device* mengakhirinya.
- Saat **Masukkan ke Yoto saya**, browser membaca ZIP Yoto buku dari kanal sepotong-sepotong (atau postingan itu sendiri jika berupa ZIP atau satu file audio) dan mengunggah setiap trek langsung ke Yoto. Anggota harus berada di kanal; jika tidak, halaman memberitahukannya. Postingan RAR dan 7z tanpa ZIP Yoto tidak bisa dibaca di browser.
- Anggota juga bisa memilih ZIP Yoto atau file audio yang tersimpan di perangkatnya sebagai gantinya.

Klien browsernya adalah [mtcute](https://github.com/mtcute/mtcute) (MIT), dibundel di `app/static/vendor/` oleh `tools/tg-client/build.sh`; klien hanya dimuat saat seseorang mengetuk tombolnya. Klien hanya meminta alamat unggahan sekali pakai kepada Yoto, lalu mengunggah sampul dan satu ikon per trek dan membuat kartu *Make Your Own*. Buku dengan lebih dari 100 trek menjadi beberapa kartu. Anggota menautkan kartu itu ke kartu Yoto kosong di aplikasi Yoto. Kemajuannya tampil di halaman buku dan anggota mendapat notifikasi saat selesai.

Content-Security-Policy halaman lalu mengizinkan browser terhubung ke alamat unggahan Yoto (`YOTO_UPLOAD_ORIGIN`, bawaan `https://yoto-media-api-prod-uploads.s3.eu-west-2.amazonaws.com`) dan ke server web Telegram (`wss://*.web.telegram.org`), ditambah WebAssembly (`'wasm-unsafe-eval'`, untuk enkripsi Telegram), dan tidak ada yang lain. Jika suatu saat Yoto memindahkannya, unggahan gagal dengan "Yoto gave an unexpected upload address" di log; isi `YOTO_UPLOAD_ORIGIN` dengan alamat baru.

1. Masuk di [dashboard.yoto.dev](https://dashboard.yoto.dev) dan buat aplikasi (atau pakai yang sudah ada).
2. Tambahkan `https://<your SITE_URL>/yoto/callback` sebagai **Allowed Callback URL**.
3. Taruh client ID-nya di `.env` sebagai `YOTO_CLIENT_ID` lalu mulai ulang.

Anggota masuk di Yoto sendiri (OAuth dengan PKCE); perpustakaan tidak pernah melihat kata sandi Yoto mereka. Perpustakaan hanya meminta `user:content:manage offline_access`, menyimpan token dalam keadaan terenkripsi dengan kunci yang diturunkan dari `SECRET_KEY` (mengubah `SECRET_KEY` berarti semua orang menghubungkan ulang), dan hanya memakainya untuk kartu milik anggota itu; token tidak pernah sampai ke browser. *Disconnect Yoto* menghapusnya. Setiap anggota bisa punya tiga buku dalam perjalanan sekaligus; unggahan yang tidak diselesaikan browser ditinggalkan setelah 6 jam.

Ikon trek: ikon yang dipilih editor atau admin untuk trek itu (ketuk ikon di daftar trek sebuah buku; kontributor bisa melakukannya untuk buku yang ia tambahkan: ikon dari perpustakaan Yoto, atau gambar sendiri), jika tidak ada, ikon yang cocok dari perpustakaan publik Yoto bila paket ikon terpasang (tidak perlu unggah), jika tidak ada, ikon yang ditampilkan situs untuk trek itu, dan jika tidak ada, angka piksel. Setiap ikon kustom diunggah sekali per anggota.

**Satu kartu dengan beberapa buku (My cards).** Anggota bisa memasukkan beberapa buku ke satu kartu: satu seri utuh (*Make one Yoto card of this series* di halaman seri), atau beberapa cerita pendek (*Add to a card with more books* di halaman buku). Setiap buku menjadi satu bab berisi treknya, jadi tombol lompat di pemutar pindah ke buku berikutnya. Anggota juga bisa memilih beberapa trek dari sebuah buku (*Or choose tracks*), misalnya beberapa lagu dari sebuah album: setiap trek yang dipilih menjadi bab tersendiri, dan hanya trek yang dipilih yang dimasukkan ke Yoto anggota. Deskripsi kartu mencantumkan buku dan trek yang dipilih. Tidak ada yang diunggah dua kali (halaman kartu bertanya ke server tepat sebelum mengunggah apa yang masih kurang, per trek). Yoto tidak menyebutkan berapa lama ia menyimpan unggahan yang tidak ada di kartu mana pun, jadi sebelum kartu dimasukkan ke Yoto, server bertanya ke Yoto, paling banyak sekali sehari per trek, apakah trek yang dipakai masih ada; trek yang hilang diunggah ulang lebih dulu: kartu memakai ulang trek yang ditinggalkan *Masukkan ke Yoto saya* di akun anggota. Buku yang belum ada di Yoto anggota dimasukkan ke sana lebih dulu saat ia memasukkan kartu ke Yoto, oleh browsernya dengan akun Telegram-nya sendiri (tanpa kartu untuk buku itu sendiri); tanpa Telegram di browser, ia lebih dulu memasukkannya ke Yoto dari halaman buku itu. Yoto mengizinkan 100 trek per kartu. Mengubah kartu (urutan, buku, sampul) lalu menekan *Perbarui kartu di Yoto saya* mengubah kartu yang sama. Menghapus kartu menanyakan apakah kartu juga dihapus dari akun Yoto anggota (dicentang secara bawaan); trek yang sudah diunggah tetap di akunnya, sehingga kartu baru bisa memakainya lagi.

Saat seseorang mengubah ikon trek, kartu yang dibuat anggota dengan *Masukkan ke Yoto saya* dikirim ulang ke Yoto dengan ikon baru, satu menit setelah perubahan terakhir. Hanya ikonnya yang berubah; audionya tetap di Yoto. Ini juga menimpa perubahan yang dibuat anggota pada kartu itu di aplikasi Yoto (judul, urutan). Kartu yang dibuat dengan ZIP Yoto dan ekstensi MYO Magic tidak bisa dijangkau: anggota tersebut mengimpor ulang ZIP-nya (admin bisa membuatnya ulang dengan *Buat ulang ZIP Yoto*).

## Direktori data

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

Dimiliki uid/gid `10001`, mode `700`.
