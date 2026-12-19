# Keamanan

Story Shelf dibuat agar aman sejak awal untuk kelompok kecil yang tertutup. Halaman ini menjelaskan apa yang dilindungi dan bagaimana caranya. Halaman ini juga memberi saran praktis untuk **orang yang meng-hosting situs**, yang menanggung sebagian besar risikonya.

- [Apa yang dilakukan aplikasi untuk melindungi Anda](#what-the-app-does-to-protect-you)
- [Model ancaman](#threat-model)
- [Saran untuk orang yang meng-hosting situs](#advice-for-the-person-hosting-the-site)
- [Daftar periksa pengamanan](#hardening-checklist)
- [Melaporkan masalah](#reporting-a-problem)

---

## Apa yang dilakukan aplikasi untuk melindungi Anda

### Akun dan sesi
- **Hanya dengan undangan.** Tidak ada yang bisa masuk tanpa admin menyetujui permintaannya. Sama sekali tidak ada konten publik; setiap halaman selain masuk/minta akses memerlukan akun, termasuk sampul dan cuplikan.
- **Kata sandi** di-hash dengan **scrypt** (N=2¹⁵, r=8, p=1, salt acak). Panjang minimal 10 karakter (12 untuk admin pertama), dan kata sandi yang mudah ditebak ditolak.
- **Perlindungan brute-force**: 20 percobaan per IP per 15 menit, dan akun terkunci 15 menit setelah 8 kata sandi salah. Alamat email yang dikenal maupun tidak membutuhkan waktu yang sama dan mendapat jawaban yang sama, sehingga penyerang tidak bisa menebak akun mana yang ada. Meminta akses tidak mengungkapkan apakah suatu alamat sudah terdaftar.
- **Sesi** ditandatangani, `HttpOnly`, `Secure` (di HTTPS) dan `SameSite=Lax`. Sesi dibuat ulang saat masuk (tanpa session fixation). Tanpa "Tetap masuk", sesi kedaluwarsa setelah 12 jam.
- **Pencabutan sesi**: mengganti atau mengatur ulang kata sandi, memblokir, atau "Keluar dari semua perangkat" langsung membatalkan semua sesi anggota itu.
- **CSRF**: setiap permintaan yang mengubah sesuatu memerlukan token per sesi.
- **Halaman admin** memerlukan akun admin. Pasang login tambahan dengan 2FA di depan `/admin` pada reverse proxy Anda (lihat di bawah); skrip Traefik memberi `/admin` router sendiri untuk itu. Admin tidak bisa memblokir, menurunkan, atau menghapus dirinya sendiri, dan admin terakhir tidak bisa menghapus akunnya.
- **Log aktivitas** untuk setiap tindakan administratif.

### Pengamanan web
- **Content-Security-Policy** yang ketat: hanya skrip, gaya, gambar, dan media milik situs sendiri. Tanpa skrip inline, tanpa sumber pihak ketiga, tanpa CDN dan tanpa font eksternal, jadi tanpa pelacakan. `frame-ancestors 'none'` memblokir clickjacking.
- `X-Content-Type-Options: nosniff`, `Referrer-Policy: no-referrer` (Telegram dan situs lain tidak pernah tahu dari halaman mana sebuah tautan berasal), `Permissions-Policy` yang ketat, `Cross-Origin-Opener/Resource-Policy`, HSTS di HTTPS.
- **Tidak diindeks**: `X-Robots-Tag: noindex, nofollow, noarchive` di setiap respons, `robots.txt` melarang semuanya, dan `<meta name="robots">`. Situs tidak akan muncul di mesin pencari.
- Halaman HTML dikirim dengan `Cache-Control: no-store`, agar komputer bersama tidak menyimpan halaman anggota di cache.
- Semua keluaran di-escape oleh auto-escaping Jinja. Semua SQL memakai parameter; nama kolom dinamis dicek terhadap skema.
- Perlindungan open-redirect pada tautan `next=`; tidak ada endpoint dokumentasi API yang terbuka.

### File dari kanal (masukan tak tepercaya)
Apa pun yang diposting di kanal dianggap berbahaya:
- Batas ukuran sebelum diunduh (`MAX_FILE_MB`).
- Arsip: total ukuran setelah diekstrak dan jumlah file dicek **sebelum** diekstrak (perlindungan bom zip). Entri yang akan keluar dari folder kerja (`../`, path absolut) dilewati, symlink dihapus, dan header ZIP yang berbohong menghentikan ekstraksi.
- Gambar didekode dengan batas piksel (perlindungan bom dekompresi) dan **dienkode ulang** menjadi JPEG baru. Metadata dan apa pun yang tersembunyi di file asli dibuang.
- Cuplikan dienkode ulang oleh ffmpeg tanpa metadata. Subproses memiliki batas waktu.
- Folder kerja dihapus setelah setiap file. Buku audionya sendiri **tidak pernah disimpan** di server, hanya metadata, sampul, dan cuplikan 30 detik. ZIP Yoto dibuat di folder kerja, diunggah ke kanal, lalu dihapus (hanya impor *uji* lokal yang menyimpannya, di `yoto-local/`, sampai Anda menghapus bukunya).
- Bot hanya perlu hak *Post messages*: bot bisa memposting dan menghapus pesan **miliknya sendiri** (ZIP Yoto dan buku yang diunggah di situs), tidak pernah milik orang lain. ZIP Yoto miliknya dikenali dan tidak pernah diproses sebagai buku.
- ***Upload a book*** (hanya admin, dengan pengecekan CSRF): hanya file audio, buku, dan arsip, nama dibersihkan dari path dan karakter tidak aman, ukuran total dalam batas `MAX_FILE_MB`, setiap potongan paling besar 16 MB dan hanya ditambahkan tepat di posisi yang diharapkan server. Potongan disimpan di `DATA_DIR/uploads/<random id>/` dan dihapus begitu bot memposting filenya (unggahan yang belum selesai setelah 24 jam). File yang diposting lalu melewati pemeriksaan yang sama seperti postingan kanal lainnya.

### Mengunduh dari situs
- Nonaktif untuk setiap akun sampai admin mengaktifkannya per akun (Admin → Anggota). Tanpa itu, `/book/<id>/download` menjawab 403.
- File dibaca dari kanal dengan sesi Telegram milik aplikasi dan dialirkan ke browser saat tiba; tidak ada yang ditulis ke disk. Hanya postingan dari buku itu sendiri (postingan asli dan ZIP Yoto-nya) yang bisa diambil, tidak pernah pesan sembarang.
- Setiap unduhan dicatat (log aktivitas, `book.download`); anggota bisa mengunduh 25 kali sehari.

### Impor dari tautan
- Hanya admin (dengan pengecekan CSRF). Login toko dienkripsi dengan kunci turunan dari `SECRET_KEY` (Fernet) dan tidak pernah dikirim ke halaman; untuk unduhan, hanya login toko itu yang ditulis ke file konfigurasi di folder kerja pribadi (`0700`/`0600`) yang kemudian dihapus. Keluaran program dicatat dengan data login disamarkan.
- Untuk Storytel, aplikasi juga masuk sendiri dengan login itu, hanya untuk menaruh buku yang diimpor di rak buku lalu mengambilnya lagi (`app/store_shelf.py`); tidak ada lagi yang dibaca atau diubah.
- audiobook-dl berjalan sebagai pengguna aplikasi di lingkungan Python sendiri, dengan lingkungan minimal dan batas waktu. File-filenya melewati impor kanal yang sama seperti postingan lain, dan dihapus setelah diposting.

### Permintaan keluar
- Aplikasi hanya menghubungi Telegram dan sumber metadata yang Anda aktifkan (Storytel, BookBeat, Spotify, Apple, Muziekweb, LibriVox, Open Library; lihat `METADATA_SOURCES`). Pencarian hanya mengirim **judul dan penulis** buku, tidak pernah apa pun tentang anggota, dan dibatasi per sumber. Hasilnya dianggap tidak tepercaya: HTML dihapus, tautan hanya dipertahankan ke situs milik sumber itu sendiri, dan sampul hanya diunduh dari host gambar mereka yang dikenal.
- Mengambil gambar apa pun (URL sampul, sampul metadata) menolak alamat privat, loopback, link-local, dan yang dicadangkan, juga setelah pengalihan (perlindungan SSRF), membatasi ukurannya, dan mengenkode ulang hasilnya. Pratinjau sampul di area admin diambil dan dienkode ulang oleh server, sehingga browser tidak pernah memuat gambar dari luar dan CSP yang ketat tetap utuh.
- Notifikasi ke admin tidak pernah berisi alamat email atau kata sandi.
- **Masukkan ke Yoto saya** (hanya dengan `YOTO_CLIENT_ID`): anggota masuk di Yoto sendiri (kode otorisasi OAuth dengan PKCE dan pengecekan `state`); aplikasi tidak pernah melihat kata sandi Yoto. Token disimpan **terenkripsi** (Fernet, kunci turunan dari `SECRET_KEY`), diperbarui di bawah kunci (refresh token Yoto hanya sekali pakai) dan dihapus saat *Disconnect Yoto*, saat akun dihapus, atau saat Yoto menolaknya. Server hanya memanggil `login.yotoplay.com` dan `api.yotoplay.com` dan **tidak pernah mengunduh atau menangani audio**: browser anggota membaca ZIP Yoto dari perangkatnya sendiri dan mengunggah trek langsung ke alamat sekali pakai yang diberikan Yoto. Server hanya meneruskan alamat di host unggah Yoto (`YOTO_UPLOAD_ORIGIN`), yang juga satu-satunya alamat luar yang diizinkan CSP untuk dihubungi halaman. Token tidak pernah sampai ke browser. Aplikasi hanya membuat kartu di akun anggota itu sendiri.
- **Ikon trek** yang diunggah anggota didekode dengan Pillow (maks. 5 MB, batas bom dekompresi), dienkode ulang menjadi PNG 16x16 dan disimpan dengan nama hash; byte yang diunggah tidak pernah disimpan atau disajikan. Setiap perubahan tercatat di log aktivitas.
- **Telegram di browser anggota** (untuk *Masukkan ke Yoto saya*): anggota masuk ke Telegram dengan akun sendiri, di browser sendiri, langsung ke server Telegram. Kode login, kata sandi, dan sesi tidak pernah sampai ke server perpustakaan; sesi disimpan di IndexedDB browser itu dan hanya dipakai untuk membaca postingan buku yang dimasukkan anggota ke Yoto. Id aplikasi (`TG_WEB_API_ID`/`TG_WEB_API_HASH`) terlihat oleh anggota yang sudah masuk, seperti cara kerja setiap klien web Telegram; id itu tidak memberi akses ke bot atau akun mana pun. Karena skrip di situs bisa memakai sesi itu, CSP yang ketat (`script-src 'self'`, tanpa skrip inline) makin penting di sini; `'wasm-unsafe-eval'` hanya mengizinkan WebAssembly, bukan `eval` JavaScript.
- **Telegram untuk anggota**: bot menautkan chat pribadi ke akun hanya dengan kode sekali pakai (berlaku 15 menit, dibandingkan dalam waktu konstan) dari halaman pengaturan anggota itu sendiri. Bot hanya menjawab `/start` dan `/stop`.

### Kontainer
- Berjalan sebagai pengguna tanpa hak istimewa (uid 10001), dengan **sistem file root hanya-baca**, **semua capability Linux dicabut**, `no-new-privileges`, batas memori dan proses, dan `tini` sebagai init.
- Tanpa socket Docker dan tanpa path host selain folder datanya sendiri.
- Port tidak pernah dibuka ke internet: Compose mengikat ke `127.0.0.1`, skrip Traefik hanya memakai jaringan Docker internal.
- `X-Forwarded-For` hanya dipercaya dari jaringan reverse proxy (`FORWARDED_ALLOW_IPS`), sehingga batas tidak bisa diakali dengan header palsu.

### Privasi (GDPR)
- Minimalisasi data: nama, email, nama pengguna Telegram opsional, nama depan/panggilan anak, favorit, unduhan, ulasan, masukan. Tanpa pelacakan, tanpa analitik, tanpa permintaan ke pihak ketiga dari browser.
- Anggota bisa **mengunduh semua datanya** (JSON) dan **menghapus akunnya** sendiri.

---

## Model ancaman

| Ancaman | Mitigasi |
|---|---|
| Orang luar menebak kata sandi | Batas, penguncian akun, hashing kuat, hanya dengan undangan, pemblokiran IP opsional di proxy (CrowdSec, fail2ban) |
| Cookie sesi dicuri | Cookie HttpOnly/Secure, hanya HTTPS, "Keluar dari semua perangkat", sesi pendek tanpa "Tetap masuk" |
| Anggota jahat (XSS lewat ulasan, dll.) | Auto-escaping + CSP ketat tanpa skrip inline |
| Akun admin dibobol | Login tambahan dengan 2FA di depan `/admin` pada proxy; log aktivitas; sedikit admin |
| File berbahaya diposting di kanal | Batas, ekstraksi aman, enkode ulang, kontainer tanpa hak istimewa dan hanya-baca |
| Server diambil alih lewat aplikasi | Bukan root, tanpa capability, sistem file hanya-baca, tanpa socket Docker, jaringan terisolasi |
| Kebocoran data lewat cadangan | Cadangan hanya berisi hash; simpan terenkripsi dan di luar server |
| Mesin pencari / pratinjau tautan membuka situs | noindex di mana-mana, `no-referrer`, setiap halaman perlu login |
| IP rumah Anda terlihat | Pakai proxy/CDN dan jangan publikasikan IP server |

Di luar cakupan: melindungi kanal Telegram itu sendiri (keamanan Telegram yang berlaku), dan admin yang berniat jahat.

---

## Saran untuk orang yang meng-hosting situs

Anda menjalankan server, memiliki domain, mengelola kanal, dan memegang data semua orang. Itu membuat Anda orang yang paling rentan, secara hukum maupun teknis. Perhatikan poin-poin ini dengan serius.

### 1. Konten dan hak cipta: Anda yang bertanggung jawab
- **Bagikan hanya audio yang boleh Anda bagikan**: rekaman Anda sendiri, karya domain publik, atau materi yang lisensinya mengizinkan dibagikan di grup Anda. Buku audio komersial dan audio dari pemutar audio anak biasanya dilindungi hak cipta. Membeli satu salinan jarang memberi Anda hak untuk membagikannya ke keluarga lain, bahkan secara pribadi.
- Membagikan materi yang dilindungi bisa berujung pada permintaan penghapusan, kehilangan akun atau kanal Telegram, tuntutan dari pemegang hak, dan di beberapa negara denda atau tanggung jawab pidana. "Itu grup tertutup" umumnya **bukan** pembelaan hukum.
- Situs tidak menyimpan file-filenya, tetapi dengan menjalankan katalog, bot, dan kanal, Anda tetap orang yang memfasilitasi berbagi.
- Hapus konten dengan cepat bila diminta, dan simpan *Log aktivitas* agar Anda bisa menunjukkan apa yang sudah Anda lakukan.
- Jika ragu, tanyakan pada pengacara di negara Anda sebelum mengundang orang.

### 2. Pisahkan identitas Anda
- Pertimbangkan **akun Telegram terpisah** (dengan nomor telepon sendiri) untuk memiliki kanal dan membuat kunci API, bukan akun pribadi Anda.
- Di kanal, biarkan **"Sign messages" nonaktif**. Gunakan nama dan deskripsi kanal yang netral tanpa nama Anda.
- Gunakan domain/subdomain yang tidak memuat nama Anda. Aktifkan **privasi WHOIS** di registrar Anda.
- Jangan memakai alamat email pribadi untuk akun admin jika Anda ingin memisahkannya.

### 3. Lindungi jaringan dan server Anda
- **Jangan pernah membuka port aplikasi secara langsung.** Hanya reverse proxy HTTPS Anda yang boleh bisa dijangkau.
- Pasang proxy/CDN di depannya (misalnya Cloudflare dengan proxy aktif). Pengunjung dan siapa pun yang mencari domain itu akan melihat IP CDN, bukan IP rumah Anda. Jangan publikasikan IP server di tempat lain juga: tanpa record DNS tanpa proxy untuk host yang sama, dan tanpa tautan langsung.
- Di server rumahan, jalankan situs di mesin/VM yang tidak berisi file pribadi Anda. Idealnya taruh di segmen jaringan terpisah (VLAN/DMZ).
- Jaga OS host, Docker, dan image tetap **diperbarui** (bangun ulang tiap bulan; Dependabot membantu). Aktifkan pembaruan keamanan otomatis di host.
- Di proxy: blokir IP yang menyalahgunakan (misalnya dengan **CrowdSec** atau **fail2ban**) dan pasang **login dengan 2FA** di depan `/admin` (misalnya Authelia atau Authentik sebagai forward-auth).
- Beri bot hanya **Post messages** di kanal (untuk ZIP Yoto) dan nonaktifkan "join groups" di @BotFather.

### 4. Lindungi data orang lain yang Anda pegang
- Menurut GDPR, Anda adalah **pengendali data** untuk data anggota Anda. Kumpulkan sesedikit mungkin (aplikasi sudah melakukannya), beri tahu anggota apa yang Anda simpan (halaman Pengaturan melakukannya), dan hapus akun bila diminta.
- **Enkripsi cadangan** dan simpan di luar server. Cadangan yang dicuri mengungkap nama, alamat email, dan apa yang didengarkan keluarga-keluarga.
- Batasi jumlah admin. Semua yang punya hak admin bisa melihat alamat email dan riwayat unduhan.
- Jangan bagikan tangkapan layar area admin.

### 5. Rahasia
- `.env` diberi `chmod 600`, tidak pernah di-commit, dan tidak pernah ditempel di chat atau issue.
- Jika ada rahasia yang bocor:
  - `SECRET_KEY`: ganti. Semua orang akan keluar.
  - `TG_BOT_TOKEN`: di @BotFather gunakan `/revoke`, lalu perbarui `.env`.
  - `TG_API_HASH`: di my.telegram.org, lalu perbarui `.env`.
  - Dalam setiap kasus, periksa juga *Log aktivitas*.
- Hapus `SETUP_TOKEN` setelah admin pertama dibuat.
- Gunakan pengelola kata sandi dan kata sandi unik untuk akun admin; aktifkan 2FA di login proxy, GitHub, registrar, penyedia DNS/CDN, dan Telegram (Verifikasi Dua Langkah).

### 6. Siapkan rencana keluar
Ketahui cara mematikan semuanya dengan cepat:
1. Hentikan kontainer: `docker rm -f story-shelf`.
2. Hapus kanal atau cabut tautan undangan di Telegram.
3. Hapus record DNS.
4. Hapus `data/` dan cadangan jika perlu.

---

## Daftar periksa pengamanan

- [ ] Hanya HTTPS; HTTP dialihkan; port aplikasi tidak bisa dijangkau dari luar
- [ ] Proxy/CDN menyembunyikan IP asal; privasi WHOIS aktif
- [ ] `/admin` di balik login tambahan dengan 2FA di proxy
- [ ] CrowdSec atau fail2ban aktif di proxy
- [ ] `SECRET_KEY` acak dan rahasia; `SETUP_TOKEN` dihapus
- [ ] `.env` dan `data/` bermode 600/700 dan dimiliki uid 10001
- [ ] Identitas Telegram terpisah untuk kanal; "Sign messages" nonaktif; bot hanya dengan *Post messages*; `/setjoingroups` dinonaktifkan
- [ ] Cadangan terenkripsi, di luar server, dan sudah diuji
- [ ] Bangun ulang/pembaruan bulanan; PR Dependabot ditinjau
- [ ] Hanya konten yang boleh Anda bagikan

## Melaporkan masalah

Menemukan masalah keamanan? Jangan buka issue publik. Hubungi pemilik repositori secara langsung. Lihat [SECURITY.md](../SECURITY.md).
