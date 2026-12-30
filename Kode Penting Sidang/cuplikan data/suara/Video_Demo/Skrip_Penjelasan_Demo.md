# Skrip penjelasan demo DeepGuard (Bahasa Indonesia)

Video: `Demo_DeepGuard_KakZiyyan.mp4` (±2 menit 15 detik, tanpa suara; penjelasan berupa caption di bagian bawah).
Penutur: KakZiyyan saja. Model utama **B4**, pembanding **E4e**. File: `Kakziyyan_real\Suaraindo_kakziyyan.ogg` (real) dan `KakZiyyan_fake\F5TTS_Base_apin.wav` (fake).

## Alur dan narasi (bisa dibacakan langsung saat demo langsung)
1. **Pembuka (0:00)** – Demo ini hanya ilustrasi cara kerja web, bukan bukti akurasi. Bukti akurasi penelitian ada di Bab 6.
2. **Masuk (0:08)** – Mode lokal: akun hanya disimpan di peramban, tidak ada data akun di server.
3. **Beranda (0:15)** – Tombol Mulai Deteksi, total file dianalisis, dan riwayat.
4. **Setelan (0:20)** – Model Alvin yang aktif adalah B4 (XGBoost, 280 fitur MFCC+LFCC), model utama demo.
5. **B4 – suara asli (0:26)** – Unggah audio asli, mulai deteksi. Hasil: **asli**, P(deepfake) 28,8% (di bawah ambang EER ≈ 37%) → benar.
6. **B4 – suara palsu (0:46)** – Unggah F5-TTS. Hasil: **deepfake**, P(deepfake) 57,9% → benar.
7. **Ganti ke E4e (1:07)** – Di Setelan pilih E4e (XGBoost forensik, 22 fitur residual LPC + modulasi).
8. **E4e – suara asli (1:30)** – Hasil: **deepfake**, 74,6% → **salah** (asli ditandai palsu). E4e cenderung terlalu curiga pada suara asli.
9. **E4e – suara palsu (1:51)** – Hasil: deepfake, 84,0% → benar, lebih yakin daripada B4.
10. **Riwayat & kesimpulan (2:01–2:15)** – B4 benar 2/2, E4e benar 1/2 pada file demo ini. Sejalan dengan uji eksternal: B4 67,65% vs E4e 56,98%. Satu penutur = ilustrasi, bukan bukti; bukti lengkap di Bab 6.

## Catatan kejujuran
- Angka di video adalah hasil satu kali jalan nyata di web (P(deepfake) sedikit berbeda dari catatan 0,27/0,55/0,72/0,82 karena dibulatkan/ekstraksi ulang).
- Jangan klaim akurasi dari 2 file ini. Fake cadangan (E2TTS_Base_apin.wav) tidak dipakai; VoxCPM_kakziyyan_en.mp3 sengaja dihindari.
