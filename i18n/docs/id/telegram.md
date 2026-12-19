# Menyiapkan Telegram

Story Shelf membaca satu atau beberapa kanal Telegram lewat sebuah **bot**. Bot hanya memposting satu jenis pesan di sana: sebuah **ZIP Yoto** untuk setiap buku audio, sebagai balasan pada postingan aslinya (lihat [ZIP Yoto](#yoto-zips)). Bot tidak pernah menyunting atau menghapus postingan orang lain. Diperlukan empat nilai: `TG_API_ID`, `TG_API_HASH`, `TG_BOT_TOKEN`, dan `TG_CHANNEL`.

> Kenapa perlu kunci API *dan* bot? Bot API biasa tidak bisa mengunduh file lebih dari 20 MB. Story Shelf memakai protokol MTProto milik Telegram (lewat Telethon) dengan login bot, yang mampu menangani file hingga 2 GB. MTProto memerlukan id/hash aplikasi, tetapi yang login adalah bot, bukan akun pribadi Anda.

## 1. Id dan hash API

1. Buka <https://my.telegram.org> dan masuk dengan nomor telepon Anda.
2. Buka **API development tools** dan buat aplikasi (nama apa saja, mis. "Story Shelf"; platform "Other").
3. Salin **App api_id** → `TG_API_ID` dan **App api_hash** → `TG_API_HASH`.

Perlakukan hash itu seperti kata sandi. Hash itu terikat ke akun Telegram Anda.

## 2. Buat bot

1. Buka **@BotFather** di Telegram dan kirim `/newbot`.
2. Pilih nama dan nama pengguna (harus diakhiri `bot`).
3. Salin tokennya → `TG_BOT_TOKEN`.
4. Pengamanan yang disarankan, juga di @BotFather:
   - `/setjoingroups` → **Disable**, agar tidak ada yang bisa menambahkan bot Anda ke grup lain
   - `/setprivacy` → **Enable**

## 3. Buat kanal

1. Kanal baru → pilih nama → **Pribadi**.
2. Pengaturan kanal:
   - **Tanda tangani pesan: nonaktif.** Dengan begitu nama Anda tidak muncul di bawah postingan.
   - **Batasi penyimpanan konten: nonaktif.** Jika tidak, anggota tidak bisa mengunduh.
   - Buat **tautan undangan** (Tautan undangan → Buat). Untuk kontrol lebih, Anda bisa membuat tautan yang memerlukan persetujuan admin ("Request admin approval"). Taruh di `TG_CHANNEL_INVITE`.
3. **Tambahkan bot sebagai admin**: Kanal → Admin → Tambah admin → cari bot Anda. Beri hanya hak-hak ini dan matikan semua yang lain:
   - **Posting pesan**, untuk ZIP Yoto. Tanpa hak ini semuanya tetap berjalan, tetapi tidak ada ZIP Yoto yang dibuat (buku menampilkan galatnya di *Admin → Buku*).
   - **Undang pengguna lewat tautan**, agar anggota bisa masuk sendiri (lihat *Anggota dan kanal* di bawah).
   - **Blokir pengguna**, agar orang yang Anda hapus atau blokir di perpustakaan juga dikeluarkan dari kanal.

   Biarkan *Sunting pesan orang lain* dan *Hapus pesan orang lain* **nonaktif**: bot tetap bisa menghapus postingannya sendiri, dan tidak lebih. Bot hanya menerima postingan kanal jika ia admin. *Admin → Kanal* memberi peringatan bila ada hak yang kurang.

### Anggota dan kanal

Anggota yang menghubungkan Telegram (*Pengaturan → Notifications → Connect Telegram*, satu ketukan pada tautan yang membuka bot) dikenali bot lewat akun Telegram-nya. Tidak ada yang perlu mengetik nama pengguna Telegram.

- Bot lalu mengirimkan **tautan undangan pribadi** untuk setiap kanal perpustakaan. Tautan itu mengajukan permintaan bergabung, dan bot **langsung menerimanya** karena mengenal akunnya. Permintaan dari orang lain tetap menunggu Anda, seperti sebelumnya.
- Saat Anda **memblokir**, **menghapus**, atau **menolak** seseorang di *Admin → Anggota*, atau orang itu menghapus akunnya sendiri, bot mengeluarkannya dari setiap kanal perpustakaan dan membatalkan tautan undangan pribadinya. Ia tetap diblokir di sana, jadi tautan lama tidak membawanya kembali; membuka blokir atau menyetujuinya lagi mencabut blokir itu dan mengirim undangan baru.
- Anggota yang bergabung tanpa bot (dengan tautan umum `TG_CHANNEL_INVITE`) juga tidak masalah, tetapi perpustakaan tidak tahu akun Telegram mana miliknya: halaman anggota menyebutkan hal itu, dan Anda sendiri yang mengeluarkannya dari kanal. Minta anggota seperti itu menghubungkan Telegram di *Pengaturan*; setelah semua melakukannya, Anda bisa mencabut tautan umum di Telegram.

## 4. Cari id kanal

Cara termudah: teruskan postingan apa saja dari kanal ke **@userinfobot** atau **@RawDataBot**. Bot itu menampilkan id seperti `-1001234567890`. Taruh di `TG_CHANNEL`.

Untuk kanal publik, Anda bisa memakai `@channelname` sebagai gantinya.

### Lebih dari satu kanal

Tuliskan beberapa kanal, dipisahkan koma. Berikan tautan undangan dalam urutan yang sama (kosongkan satu tempat untuk kanal tanpa tautan):

```
TG_CHANNEL=-1001234567890,-1009876543210,@publicchannel
TG_CHANNEL_INVITE=https://t.me/+AbCd,,https://t.me/publicchannel
```

- Lakukan langkah 2–3 di **setiap** kanal: bot harus menjadi admin di masing-masing. Kanal yang tidak bisa dibuka bot dilewati dan tercantum di *Admin → Kanal*; yang lain tetap berjalan.
- Semua kanal mengisi satu perpustakaan. File yang sama di dua kanal diimpor sekali (postingan kedua adalah *duplikat yang dilewati*).
- ZIP Yoto diposting di kanal asal buku, dan *Buka di Telegram* menautkan ke sana. Anggota perlu bergabung ke kanal itu untuk membuka postingannya; *Pengaturan* menampilkan semua tautan undangan.
- Kanal pertama adalah kanal utama: buku yang diimpor sebelum versi 1.4 menjadi miliknya, jadi tetap letakkan kanal lama Anda di urutan pertama.

### Menyalin buku dari kanal yang hanya dibaca

Jika Anda sudah menyimpan buku audio di kanal milik sendiri dan ingin bot tidak mengubahnya, masukkan kanal itu di `TG_SOURCE_CHANNEL` (dipisahkan koma jika lebih dari satu):

```
TG_CHANNEL=-1001234567890          # the library channel (members join this one)
TG_SOURCE_CHANNEL=-1005555555555   # your own channel: read only
```

- Bot **tidak pernah memposting, menyunting, atau menghapus apa pun** di kanal sumber. Bot menyalin setiap postingan buku dari sana (file, keterangannya, dan foto sampulnya) ke `TG_CHANNEL` pertama sebagai postingan biasa, tanpa judul *Diteruskan dari*, sehingga anggota tidak pernah melihat kanal sumber. Salinan itu diimpor seperti postingan lain dan mendapatkan ZIP Yoto-nya di sana.
- Saat mulai, bot menyalin setiap buku yang sudah ada di kanal sumber (yang tertua dulu, masing-masing sekali, berjeda beberapa detik agar tetap dalam batas Telegram), lalu menyalin postingan baru saat masuk. Menyunting keterangan di kanal sumber memperbarui salinannya. Menghapus postingan di kanal sumber **tidak** menghapus salinannya.
- Hanya file buku audio dan buku yang disalin (bersama foto sampul miliknya), bukan pesan obrolan atau foto lain. File dikirim ulang lewat referensi, jadi tidak ada yang diunduh untuk salinannya dan tidak ada batas ukuran.
- Gunakan hanya kanal yang filenya boleh Anda bagikan kepada anggota: semua yang ada di kanal sumber akan masuk ke kanal perpustakaan.
- Tambahkan bot ke kanal sumber sebagai admin (bot hanya melihat postingan kanal sebagai admin). Di sana bot **tidak perlu hak apa pun**: matikan semuanya.

### Salinan sekali dari kanal yang tidak bisa ditambahi bot

Jika Anda hanya anggota sebuah kanal (sehingga bot tidak bisa bergabung), `tools/copy_channel.py` menyalin postingan buku dari sana sekali ke kanal perpustakaan Anda dengan **akun Anda sendiri**, di komputer Anda sendiri:

```
python tools/copy_channel.py --from @somechannel --to -1001234567890 --dry-run   # list first
python tools/copy_channel.py --from @somechannel --to -1001234567890
```

Skrip itu meminta `TG_API_ID`/`TG_API_HASH` (atau membacanya dari lingkungan), nomor telepon Anda, dan kode login. Login hanya disimpan di memori dan diakhiri saat skrip selesai; tidak ada yang disimpan di server. Menjalankannya lagi hanya menyalin postingan baru. Salin hanya materi yang boleh Anda bagikan kepada anggota.

## 5. Notifikasi (opsional)

Untuk menerima pesan saat ada permintaan akses dan masukan baru:
1. Kirim pesan apa saja ke **@userinfobot** untuk melihat id pengguna Anda → `TG_ADMIN_CHAT`.
2. Buka bot *Anda* dan tekan **Start** sekali; jika tidak, bot tidak diizinkan mengirimi Anda pesan.
3. Uji di **Admin → Kanal → Kirim notifikasi uji**.

### Notifikasi untuk anggota

Anggota bisa menghubungkan Telegram di *Pengaturan → Notifications*: mereka mendapat tautan sekali pakai ke bot Anda, menekan **Start**, dan sejak itu bot mengirimkan notifikasi mereka (buku baru dalam seri dan dari penulis yang mereka ikuti, kabar tentang permintaan mereka, buku yang sudah ada di Yoto mereka). `/stop` di bot mematikannya. Bot hanya menjawab `/start` dan `/stop`; bot tidak membaca pesan pribadi lainnya.

## 6. Mulai ulang dan periksa

Mulai ulang kontainer. **Admin → Kanal** seharusnya menampilkan *Terhubung*, dan setiap file yang sudah ada di kanal diimpor. Kanal besar bisa memakan waktu: setiap file diunduh sekali untuk membaca treknya dan membuat cuplikan, lalu dihapus lagi.

Sesi login Telegram disimpan di `data/telegram.session`. Jaga kerahasiaannya, karena sesi itu berfungsi sebagai login bot.

---

## Memposting buku

Unggah file ke kanal, atau gunakan **Admin → Upload a book** di situs: bot lalu mempostingnya untuk Anda (lihat [panduan admin](admin-guide.md#upload-a-book)).

| Apa | Hasil |
|---|---|
| ZIP / 7Z / RAR berisi trek MP3/M4A/… | Daftar trek dari file (urutan alami), sampul dari gambar tertanam atau gambar di dalam arsip |
| Satu MP3 / M4B / M4A | Bab dari file (jika ada), sampul tertanam |
| ZIP berisi trek **dan** PDF/EPUB | Tipe *Audio + buku* |
| Hanya PDF / EPUB | Tipe *Buku* |

**Sampul**: posting foto tepat *sebelum* file, dalam album yang sama, atau sebagai *balasan* untuk file itu. Tanpa foto, aplikasi memakai sampul dari kecocokan yang pasti di salah satu [sumber metadata](configuration.md#metadata-sources), lalu sampul tertanam atau gambar di dalam arsip.

**Judul dan penulis** diambil dari nama file `Author - Title.zip` dan tag audio. Narator, deskripsi, seri, penerbit, ISBN, dan kategori diisi dari sumber metadata bila kecocokannya pasti (lihat [konfigurasi](configuration.md#metadata-sources)). Timpa apa saja dengan keterangan:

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

Kunci dalam bahasa lain berfungsi bila bahasa itu punya [daftar kata](translating.md#word-lists) (`caption_keys`-nya). `Themes: dinosaurs, space` menetapkan tema; kata tema dari daftar kata juga dikenali. Tagar adalah jalan pintas: `#en #fr` untuk bahasa, `#3-5` untuk usia, `#bedtime #animals …` untuk kategori dan tema, `#podcast` untuk tipe. Teks lainnya menjadi deskripsi.

Tanpa keterangan, usia diambil dari sumber metadata (tag "3 sampai 6 tahun" dari Storytel) atau dari deskripsi ("mulai 4 tahun", "usia 6-8"), seri dari sumber atau dari judul ("Moon Fox 3 - …", "… (Harbour Tales #2)", atau seri yang sudah ada di perpustakaan), dan tema dari tag sumber dan judul.

**Memposting buku yang sama dua kali** tidak masalah: salinan yang persis sama dilewati otomatis (lihat [panduan admin](admin-guide.md#duplicates)).

**Menyunting keterangan nanti** memperbarui perpustakaan otomatis. **Menghapus postingan** menyembunyikan buku (dan *Admin → Pemeliharaan* bisa membersihkannya).

Kategori: adventure, animals, bedtime, biography, childrens, christian, classics, comics, fairy-tales, fantasy, fiction, history, holidays, humor, learning, music, mystery, mythology, nonfiction, picture-books, poetry, science, science-fiction, sports, travel, young-adult, other.

## ZIP Yoto

Untuk keluarga yang punya pemutar Yoto, setiap buku audio juga ditawarkan sebagai **ZIP Yoto**: satu arsip yang diimpor sekaligus oleh ekstensi browser gratis [Yoto MYO Magic](https://chromewebstore.google.com/detail/yoto-myo-magic/iehnjhgdgfepcjlbfkpngibijmffcmpp) (di my.yotoplay.com: *Make Your Own → Import Playlist*). Setelah memproses sebuah postingan, bot membalasnya dengan ZIP itu. Di halaman buku, anggota lalu melihat **Unduh untuk Yoto**, dan file aslinya tetap tersedia di sebelahnya.

Isi ZIP:

```
Book title/
├── cover.jpg            the book's cover, large enough for the extension to use it as card art
├── 01 - Track title.mp3 the tracks in order (formats Yoto can't play are converted to MP3)
├── 02 - …
└── icons/01.png …       a 16×16 icon per track
```

- **Ikon**: trek yang judulnya jelas menyebut sesuatu (naga, bulan, kereta…, dalam bahasa Inggris atau dalam bahasa buku bila punya [daftar kata](translating.md#word-lists)) mendapat ikon yang cocok dari perpustakaan ikon publik Yoto; trek lain mendapat angka piksel. Perpustakaan ikon adalah paket opsional di `DATA_DIR/yoto-icons` (lihat [konfigurasi](configuration.md#yoto-icon-pack)); tanpa itu, semua trek mendapat angka.
- **Satu file panjang** (misalnya M4B) dipotong per bab, atau menjadi bagian sekitar satu jam jika tidak punya bab.
- **Lebih dari 100 trek** (batas kartu Yoto) atau lebih besar dari `YOTO_MAX_ZIP_MB`: buku dibagi menjadi beberapa ZIP, *bagian 1 dari 2*, dan seterusnya.
- **Sudah ZIP Yoto yang bagus?** Jika ZIP yang diunggah sudah punya ikon bernomor untuk setiap trek dan sampul, ZIP itu tidak dikemas ulang: *Unduh untuk Yoto* mengarah ke postingan asli.
- Mengubah audio (file baru di postingan) membuat ZIP baru dan menghapus yang lama. *Admin → Buku → Buat ulang ZIP Yoto* melakukannya secara manual, juga untuk banyak buku sekaligus; ringkasan menunjukkan buku mana yang belum punya.
- Postingan milik bot sendiri tidak pernah diimpor sebagai buku.
