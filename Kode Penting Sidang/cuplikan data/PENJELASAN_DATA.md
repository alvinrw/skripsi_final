# Penjelasan data contoh fitur

Folder ini berisi 8 baris contoh hasil ekstraksi fitur: 4 suara Fake dari 4 generator yang berbeda dan 4 suara Real. Satu baris mewakili satu potongan audio 2 detik. Kedua file memuat 8 potongan yang sama dengan urutan yang sama.

| File | Isi | Jumlah fitur |
|---|---|---|
| `fitur_cepstral_280.xlsx` | MFCC dan LFCC | 280 |
| `fitur_forensik_22.xlsx` | Residual LPC dan modulasi | 22 |

Buka yang `.xlsx`. Angkanya ditampilkan dibulatkan supaya mudah dibaca, tetapi nilai lengkapnya tetap tersimpan di dalam sel. File `.csv` dengan nama yang sama berisi data yang sama, memakai titik koma sebagai pemisah kolom dan koma sebagai tanda desimal supaya cocok dengan Excel berformat Indonesia. Untuk membacanya di pandas: `pd.read_csv(nama_file, sep=";", decimal=",")`.

## Diambil dari mana

Nilai fitur diambil dari `Teknikal/fase_1/skripsi_residual_modulasi/results/features_test.csv` (data uji, 7.912 baris). Tidak ada fitur yang dihitung ulang dan tidak ada data penelitian yang diubah.

| No | Label | Asal suara | ID potongan | File sumber (di dalam `Teknikal/fase_1/`) | Detik |
|---|---|---|---|---|---|
| 1 | Fake | OpenVoice | `fake_zahra_teks_uji_coba_audio_10_513846_chunk11` | `Folder_dataset/testing/OpenVoice/Female/zahra/zahra_teks_uji_coba_audio_10.wav` | 22–24 |
| 2 | Fake | F5-TTS | `fake_teks_uji_coba_audio_10_07f222_chunk10` | `Folder_dataset/testing/F5TTS/Female/zahra/teks_uji_coba_audio_10.wav` | 20–22 |
| 3 | Fake | E2-TTS | `fake_teks_uji_coba_audio_10_7a7fcb_chunk10` | `Folder_dataset/testing/E2TTS/Female/zahra/teks_uji_coba_audio_10.wav` | 20–22 |
| 4 | Fake | VoxCPM | `fake_teks_uji_coba_audio_12_e816bc_chunk6` | `Folder_dataset/testing/Voxcpm/Female/zahra/teks_uji_coba_audio_12.wav` | 12–14 |
| 5 | Real | Rekaman manusia | `real_1089-134686-0002_3c6cd5_chunk1` | `Folder_dataset/Suara_real/downloaded_real/userlibri/audio_data/test-clean/speaker-1089-book-4217/1089-134686-0002.flac` | 2–4 |
| 6 | Real | Rekaman manusia | `real_03-01-01-01-01-01-17_e6cb8f_chunk0` | `Folder_dataset/Suara_real/downloaded_real/ravdess/Actor_17/03-01-01-01-01-01-17.wav` | 0–2 |
| 7 | Real | Rekaman manusia | `real_WhatsApp Ptt 2026-07-12 at 09.32.49 copy_df7576_chunk16` | `Folder_dataset/Suara_real/WhatsApp Ptt 2026-07-12 at 09.32.49 copy.ogg` | 32–34 |
| 8 | Real | Rekaman manusia | `real_#UBBM 08_26_ IHSG Sudah Bullish, Investor Masih Sibuk Pikirkan Pak Prabowo __ [invM9j1inoU]_946287_chunk0` | `Folder_dataset/Suara_real/#UBBM 08_26_ IHSG Sudah Bullish, Investor Masih Sibuk Pikirkan Pak Prabowo __ [invM9j1inoU].mp3` | 0–2 |

Keempat contoh Fake memakai suara tiruan penutur yang sama (zahra), supaya yang berbeda generatornya. Teks dan bagian kalimatnya tidak selalu sama.

Kolom `generator_id` di data asli tidak berisi nama generator. Nama generator di sini ditentukan dari folder file sumbernya, yang dilacak lewat kode 6 karakter pada ID potongan dan daftar file di `results/dataset_recap_raw.csv`.

## Lima kolom pertama adalah keterangan, bukan fitur

`label`, `asal_suara`, `utterance_id` (ID potongan), `file_sumber`, dan `detik_mulai` (posisi awal potongan di file sumber). Jadi file cepstral punya 5 + 280 = 285 kolom dan file forensik punya 5 + 22 = 27 kolom.

## Rincian 280 fitur cepstral

| Kelompok | Hitungan | Jumlah |
|---|---|---|
| MFCC (`mfcc_...`) | 20 koefisien x 4 statistik | 80 |
| Delta MFCC (`mfcc_d1_...`) | 20 koefisien x 4 statistik | 80 |
| Delta-delta MFCC (`mfcc_d2_...`) | 20 koefisien x 4 statistik | 80 |
| LFCC (`lfcc_...`) | 20 koefisien x 2 statistik | 40 |
| **Total** | 240 MFCC + 40 LFCC | **280** |

Empat statistik MFCC adalah mean, std, Q25, dan Q75. LFCC hanya memakai mean dan std. Contoh membaca nama kolom: `mfcc_d1_std_05` adalah simpangan baku delta MFCC untuk koefisien nomor 05 (penomoran mulai dari 00).

## Rincian 22 fitur forensik

| Kelompok | Hitungan | Jumlah |
|---|---|---|
| Residual LPC (`res_...`) | 5 besaran x 3 statistik | 15 |
| Modulasi (`mod_...`) | 4 pita + centroid + entropy + depth | 7 |
| **Total** | | **22** |

- Lima besaran residual: energy, entropy, pred_error, irregularity, kurtosis. Tiga statistiknya: mean, std, median. Akhiran `p16` berarti LPC orde 16.
- Empat pita modulasi: 0,5–2 Hz, 2–4 Hz, 4–8 Hz, dan 8–20 Hz.

## Cara jumlahnya dicek

1. Kolom dihitung di ketiga file fitur (latih 36.861 baris, validasi 7.882, uji 7.912). Susunan kolomnya sama: 310 kolom = 280 cepstral + 22 forensik + 8 kolom keterangan.
2. Rumus jumlah fitur dicocokkan dengan kode `spectral_features.py`, `lfcc.py`, `residual_features.py`, `modulation_features.py`, dan `train_baseline.py`.
3. Jumlah masukan dibaca dari model hasil latih ulang: B0 = 240, B1 = 40, B2 dan B4 = 280, E4a = 15, E4b = 7, E4c dan E4e = 22. B3 dan E4d tidak dibuka; menurut kode, keduanya memakai kelompok 280 dan 22 fitur.

Catatan: 2 dari 52.655 baris punya kolom forensik yang kosong, yaitu `real_true-3(1)_e06aab_chunk6` (latih) dan `real_true-3_2b47ff_chunk6` (validasi). Audionya hening total (semua sampel bernilai 0), jadi fitur forensiknya tidak terisi. Keduanya tidak termasuk 8 contoh di sini.
