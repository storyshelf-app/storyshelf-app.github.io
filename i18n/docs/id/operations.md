# Operasional

## Cadangan

Yang penting:

| Path | Alasan | Bisa dibuat ulang? |
|---|---|---|
| `data/library.db` | anggota, buku (termasuk suntingan manual), ulasan, favorit | **Tidak, cadangkan** |
| `data/telegram.session` | login bot | Ya (login ulang otomatis) |
| `data/media/` | sampul dan cuplikan | Ya (*Proses ulang*); sampul yang diunggah akan hilang |

**Cadangan tiap malam (host Docker apa pun):**

```bash
sudo crontab -e
# 02:15 every night, keep 14 days
15 2 * * * BASE=/opt/story-shelf /opt/story-shelf/src/deploy/backup.sh >/dev/null
```

Ini menulis `library-YYYY-MM-DD.db` dengan backup online SQLite, jadi tetap konsisten meski aplikasi sedang berjalan. Lalu salin `/opt/story-shelf/backups` **ke luar server dan terenkripsi**, misalnya dengan restic ke penyimpanan yang kompatibel dengan S3. Cadangan berisi data pribadi dan hash kata sandi.

Anda juga bisa mengunduh cadangan kapan saja dari **Admin → Pemeliharaan**.

**Memulihkan**

```bash
docker stop story-shelf
cp backups/library-2026-12-01.db data/library.db
rm -f data/library.db-wal data/library.db-shm
chown 10001:10001 data/library.db
docker start story-shelf
```

## Memperbarui

Skrip Traefik: jalankan lagi. Skrip mengambil kode, membangun ulang (dengan pembaruan keamanan terbaru dari image dasar) dan memulai ulang:

```bash
sudo bash /opt/story-shelf/src/deploy/traefik/run.sh
```

Docker Compose:

```bash
cd /opt/story-shelf/src && git pull && docker compose up -d --build
```

Skema database dibuat dan diperbarui otomatis saat mulai. Bangun ulang setidaknya sebulan sekali, meski tanpa perubahan kode, agar image dasar dan ffmpeg mendapat patch keamanan. Dependabot membuka pull request untuk paket Python baru, image dasar Docker, dan GitHub Actions.

## Pemantauan

- `GET /health` mengembalikan `{"ok": true}`. Arahkan Uptime Kuma (atau sejenisnya) ke `https://HOST/health`.
- Kontainer memiliki `HEALTHCHECK` Docker; `docker ps` menampilkan *healthy*.
- Log: `docker logs -f story-shelf`. Login yang gagal dan akun yang terkunci dicatat sebagai peringatan.
- **Admin → Ringkasan** menampilkan peringatan untuk semua yang perlu perhatian.

## Pemecahan masalah

| Gejala | Solusi |
|---|---|
| Kontainer berhenti dengan *SECRET_KEY must be set* | Isi `SECRET_KEY` 32+ karakter di `.env`. |
| *Permission denied* pada `/data` | `sudo chown -R 10001:10001 data && sudo chmod 700 data` |
| Kanal *Tidak terhubung*: `ChannelPrivateError` / `ChannelInvalidError` | Bot bukan admin kanal, atau `TG_CHANNEL` salah (harus diawali `-100`). Jika ada beberapa kanal, hanya kanal yang tidak bisa dibuka bot yang dilewati; *Admin → Kanal* menampilkannya. |
| Kanal *Tidak terhubung*: `ApiIdInvalidError` | `TG_API_ID`/`TG_API_HASH` salah. |
| Kanal *Tidak terhubung*: `AccessTokenInvalidError` | Token bot salah atau dicabut. |
| Postingan baru tidak muncul | Periksa *Admin → Kanal*. Apakah antrean macet atau postingan gagal? Klik *Pindai kanal sekarang*. |
| *Buka di Telegram* mengatakan postingan tidak ada | Anggota itu tidak ada di kanal. Kirimkan tautan undangan. |
| Semua orang keluar dari akunnya | `SECRET_KEY` berubah. |
| Terkunci sebagai satu-satunya admin | `docker exec -it story-shelf python -c "from app import db,auth; db.init(); db.run(\"UPDATE users SET pw_hash=?, locked_until=0, failed_logins=0 WHERE email=?\", auth.hash_pw('NEW-LONG-PASSWORD'), 'you@example.com')"`. Lalu masuk dan ganti kata sandinya. |
