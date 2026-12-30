# Uji koefisien dan isi fitur MFCC dan LFCC

Uji tambahan, dibuat 26 Desember 2026, **sesudah** skripsi selesai. Jadi ini bukan alasan awal memilih pengaturan fitur.
Data, model, dan angka skripsi tidak diubah.

## Isi folder

| File | Isi |
|---|---|
| `Jawaban_Sidang.docx` | Jawaban MFCC dan LFCC untuk dosen |
| `Perbandingan_Koefisien.xlsx` | Semua angka, satu sheet per uji |
| `grafik_koefisien.png` | Grafik 5 sampai 40 koefisien |
| `data/` | Hasil ekstraksi fitur (dibuka dengan Python) dan angka mentah |
| `kode/` | Skrip ekstraksi (1, 3) dan uji data internal (2, 4) |

Semua angka di bawah adalah ROC-AUC, makin tinggi makin baik. Jumlah terbaik dipilih dari data validasi.

## 1. Jumlah koefisien

| Fitur | Model | Terbaik | Validasi: terbaik / 20 | Eksternal: terbaik / 20 |
|---|---|---|---|---|
| MFCC | SVM | 5 | 0,711 / 0,691 | 0,630 / 0,718 |
| MFCC | XGBoost | 13 | 0,770 / 0,764 | 0,750 / 0,714 |
| LFCC | SVM | 5 | 0,779 / 0,725 | 0,611 / 0,647 |
| LFCC | XGBoost | 10 | 0,787 / 0,778 | 0,651 / 0,614 |

20 koefisien bukan yang terbaik di data internal, dan tidak ada satu angka yang selalu menang. Untuk LFCC, tidak ada selisih yang berarti di data eksternal.

## 2. Isi fitur MFCC (20 koefisien)

| Isi | Jumlah | Validasi SVM / XGBoost | Eksternal SVM / XGBoost |
|---|---|---|---|
| Lengkap (skripsi) | 240 | 0,691 / 0,764 | 0,718 / 0,714 |
| Tanpa delta-delta | 160 | 0,699 / 0,766 | 0,598 / 0,630 |
| Rata-rata saja | 60 | 0,660 / 0,769 | 0,544 / 0,524 |
| Simpangan baku saja | 60 | 0,728 / 0,771 | 0,820 / 0,800 |

Delta-delta dan informasi sebaran berguna di data eksternal, tetapi empat statistik sekaligus bukan yang terbaik.

## 3. Isi fitur LFCC (20 koefisien)

| Isi | Jumlah | Validasi SVM / XGBoost | Eksternal SVM / XGBoost |
|---|---|---|---|
| Rata-rata + simpangan baku (skripsi) | 40 | 0,725 / 0,778 | 0,647 / 0,614 |
| Ditambah kuartil | 80 | 0,725 / 0,771 | 0,651 / 0,607 |
| Ditambah delta + delta-delta | 120 | 0,681 / 0,768 | 0,736 / 0,655 |
| Lengkap seperti MFCC | 240 | 0,691 / 0,759 | 0,736 / 0,663 |

Kuartil tidak menambah hasil. Delta dan delta-delta menurunkan hasil di validasi, tetapi menaikkan hasil di data eksternal.

## Batasan

- Di data internal ada potongan audio yang sama persis tetapi berlabel Real dan Fake. Fitur yang lebih rinci makin sering salah pada pasangan ini, sehingga fitur yang lebih sedikit terlihat unggul di data internal.
- Potongan dari rekaman yang sama ada di data latih dan data uji, jadi angka internal tanpa potongan kembar (sekitar 0,99) terlalu optimistis.
- Data eksternal hanya 272 file dari 17 penutur, dan banyak pembandingan dilakukan sekaligus. Sebagian selisih bisa muncul kebetulan.
- SVM dihitung dengan pustaka yang lebih cepat dari yang dipakai skripsi. Selisih AUC-nya paling besar sekitar 0,001.
