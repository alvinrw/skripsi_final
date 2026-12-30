# Uji fitur forensik: 22 fitur dan orde LPC

Uji tambahan, dibuat 26 Desember 2026, **sesudah** skripsi selesai. Jadi ini bukan alasan awal memilih 22 fitur atau orde 16.
Data, model, angka, dan naskah skripsi tidak diubah.

Semua angka adalah ROC-AUC (makin tinggi makin baik, 0,5 = menebak). Pilihan terbaik dibaca dari data validasi. Data uji dan eksternal hanya untuk mengecek.

## 1. Orde LPC (22 fitur)

| Model | Validasi: orde 16 | Validasi: terbaik | Eksternal: orde 16 | Eksternal: orde 30 |
|---|---|---|---|---|
| SVM | 0,763 | 0,763 (orde 18) | 0,618 | **0,750** |
| Random Forest | 0,562 | 0,576 (orde 30) | 0,720 | **0,805** |
| XGBoost | 0,751 | 0,754 (orde 18 dan 20) | 0,666 | **0,776** |

- Di data internal, orde 16 hampir sama dengan orde yang lebih tinggi. Orde 12 lebih rendah pada Random Forest dan XGBoost.
- Di data eksternal, orde 24 dan 30 lebih baik dari orde 16 pada ketiga model, dan selisihnya berarti.
- Orde 30 adalah orde tertinggi yang diuji, jadi titik terbaiknya mungkin lebih tinggi lagi.

## 2. Susunan fitur (orde 16)

| Susunan | Jumlah | Validasi SVM / RF / XGB | Eksternal SVM / RF / XGB |
|---|---|---|---|
| Semua (skripsi) | 22 | 0,763 / 0,561 / 0,752 | 0,618 / 0,713 / 0,681 |
| Residual saja | 15 | 0,773 / 0,574 / 0,755 | 0,645 / 0,736 / 0,681 |
| Modulasi saja | 7 | 0,609 / 0,342 / 0,577 | 0,558 / 0,501 / 0,550 |
| 12 fitur teratas (semuanya residual) | 12 | 0,771 / 0,576 / 0,759 | 0,622 / 0,695 / 0,671 |
| Tanpa simpangan baku | 17 | 0,746 / 0,537 / 0,738 | 0,596 / 0,556 / 0,547 |
| Tanpa median | 17 | 0,758 / 0,544 / 0,742 | 0,629 / 0,756 / 0,708 |

- 22 fitur bukan yang terbaik. Residual saja sama baik atau sedikit lebih baik pada ketiga model.
- Modulasi sendirian lemah, dan menambahkannya ke residual tidak menaikkan AUC.
- Simpangan baku penting: tanpa itu, AUC eksternal turun berarti pada Random Forest dan XGBoost.
- Membuang salah satu dari lima ciri residual menurunkan AUC validasi SVM paling banyak sekitar 0,02 (entropi).

## Batasan

- Di data internal ada potongan audio yang sama persis tetapi berlabel Real dan Fake. Ini menekan semua angka internal, paling terasa pada Random Forest (sampai di bawah 0,5 untuk modulasi saja). Tanpa potongan kembar saat penilaian, AUC validasi 22 fitur menjadi 0,968 sampai 0,976. Angka setinggi itu juga terbantu karena potongan dari rekaman yang sama ada di data latih dan data uji.
- Data eksternal hanya 272 file dari 17 penutur. Perubahan sangat kecil pada fitur saja bisa menggeser AUC eksternal XGBoost sekitar 0,015, jadi selisih sekecil itu jangan ditafsirkan.
- Banyak pembandingan dilakukan sekaligus, jadi sebagian selisih "berarti" bisa muncul kebetulan.
- Orde tinggi unggul di data eksternal, bukan di validasi. Kalau orde 30 dipilih karena hasil eksternal ini, data eksternal itu tidak lagi menjadi penguji yang netral.
- Ekstraksi ulang cocok dengan fitur skripsi pada orde 16 (selisih paling besar 0,1%). AUC 22 fitur juga cocok dengan skripsi (selisih paling besar sekitar 0,002).

## Temuan sampingan: metode LPC

Naskah Bab 3 menulis koefisien dihitung dengan autokorelasi/Levinson-Durbin lewat `librosa.lpc`. Dokumentasi librosa menyebut fungsi itu memakai **metode Burg**. Angka hasil tidak terpengaruh, hanya nama metodenya yang tidak tepat. Naskah belum diubah.

## Isi folder

- `Perbandingan_Forensik.xlsx`: semua angka
- `grafik_forensik.png`: grafik
- `hasil_uji_forensik.csv`: angka mentah
- `fitur_forensik_per_orde.npz`: residual 52.655 potongan pada 9 orde (dibuka dengan Python)
- `kode/`: skrip yang dijalankan; lokasi berkas di dalamnya perlu disesuaikan kalau mau dijalankan ulang
