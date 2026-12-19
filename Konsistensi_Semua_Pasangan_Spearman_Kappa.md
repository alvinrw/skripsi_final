# Konsistensi Semua Pasangan Model: Spearman & Kappa

Catatan ini menghitung seberapa "sepakat" model jalur baseline (B0–B4) dengan model jalur forensik (E4a–E4e) di data uji internal, plus satu pasangan di data eksternal. Semua angka dihitung ulang dari file hasil di `retrain_bersih/hasil_untuk_laptop/`, jadi bisa dipertanggungjawabkan.

---

## 1. Spearman dan Kappa itu apa? (analogi dua juri)

Bayangkan ada **dua juri** yang menilai ribuan potongan audio. Tiap juri memberi **skor 0 sampai 1** ("seberapa yakin ini palsu"), lalu dari skor itu memutuskan **REAL atau FAKE** pakai batas (ambang) masing-masing.

**Spearman (ρ) = apakah urutan skornya mirip?**
- Spearman tidak peduli angka skornya persis berapa, yang dilihat cuma **urutannya** (peringkat).
- Kalau audio yang dianggap "paling mencurigakan" oleh juri 1 juga dianggap paling mencurigakan oleh juri 2, Spearman tinggi.
- Nilainya −1 sampai 1. Dekat 1 = urutannya hampir sama. Dekat 0 = urutannya tidak berhubungan.
- Kalau ada skor yang kembar (seri), peringkatnya dirata-rata.

**Kappa Cohen (κ) = apakah keputusan akhirnya sama, setelah dikurangi faktor kebetulan?**
- Kappa melihat **keputusan akhir** REAL/FAKE, bukan skornya.
- Dua juri bisa saja "kebetulan" sering sama, misalnya karena keduanya cenderung bilang REAL. Kappa membuang bagian kebetulan itu.
- Rumus singkatnya: κ = (kesepakatan nyata − kesepakatan karena kebetulan) / (1 − kesepakatan karena kebetulan).
- Pembacaan kasar (Landis & Koch): < 0 buruk, 0–0,20 sangat lemah, 0,21–0,40 lemah, 0,41–0,60 sedang, 0,61–0,80 kuat, > 0,80 hampir sempurna.

**Kenapa dua-duanya dipakai?** Spearman menjawab "apakah cara mereka menilai mirip", Kappa menjawab "apakah vonis akhirnya sama". Dua model bisa urutan skornya mirip (Spearman tinggi) tapi vonisnya beda karena ambangnya beda (Kappa lebih rendah).

---

## 2. Tabel utama: 25 pasangan, data uji internal (n = 7.912 potongan audio)

Format tiap sel: **Spearman / Kappa**. Keputusan REAL/FAKE memakai **ambang masing-masing model** (kolom `used_threshold` di `metrics.csv`, split test; skor ≥ ambang = FAKE).

| Baseline \ Forensik | E4a | E4b | E4c | E4d | E4e |
|---|---|---|---|---|---|
| **B0** | 0,6115 / 0,3986 | 0,2489 / 0,1704 | 0,6418 / 0,4282 | 0,8026 / 0,7154 | 0,6858 / 0,4777 |
| **B1** | 0,6324 / 0,4102 | 0,2512 / 0,1913 | 0,6570 / 0,4423 | 0,7578 / 0,6547 | 0,6897 / 0,4731 |
| **B2** | 0,6182 / 0,4027 | 0,2476 / 0,1746 | **0,6478 / 0,4349** | 0,8053 / 0,7227 | 0,6910 / 0,4829 |
| **B3** | 0,6178 / 0,4017 | 0,2605 / 0,1508 | 0,6489 / 0,4279 | 0,8625 / 0,7758 | 0,7020 / 0,4880 |
| **B4** | 0,6481 / 0,4113 | 0,2332 / 0,1582 | 0,6699 / 0,4373 | 0,7324 / 0,6254 | 0,7172 / 0,4773 |

Ambang yang dipakai:

| Model | B0 | B1 | B2 | B3 | B4 | E4a | E4b | E4c | E4d | E4e |
|---|---|---|---|---|---|---|---|---|---|---|
| Ambang | 0,4216 | 0,3733 | 0,4250 | 0,4126 | 0,3714 | 0,3773 | 0,4507 | 0,3855 | 0,4628 | 0,3991 |

Cara baca cepat:
- Pasangan paling kompak: **B3–E4d** (0,8625 / 0,7758). Urutan skor dan vonis keduanya paling banyak yang sama.
- Pasangan paling tidak kompak: kolom **E4b** (Spearman cuma sekitar 0,23–0,26). Artinya E4b menilai audio dengan cara yang sangat berbeda dari semua baseline.
- Pasangan yang dibahas di skripsi, **B2–E4c**: Spearman 0,6478, Kappa 0,4349 (sedang).

### Jumlah 4 kategori tiap pasangan (ambang tiap model)

"Hanya B benar" = baseline benar tapi forensik salah; "Hanya E benar" = sebaliknya.

| Pasangan | Sama-sama benar | Hanya B benar | Hanya E benar | Sama-sama salah | Akurasi B | Akurasi E |
|---|---|---|---|---|---|---|
| B0–E4a | 3.891 | 803 | 1.576 | 1.642 | 0,5933 | 0,6910 |
| B0–E4b | 2.976 | 1.718 | 1.564 | 1.654 | 0,5933 | 0,5738 |
| B0–E4c | 3.907 | 787 | 1.475 | 1.743 | 0,5933 | 0,6802 |
| B0–E4d | 4.046 | 648 | 478 | 2.740 | 0,5933 | 0,5718 |
| B0–E4e | 3.938 | 756 | 1.310 | 1.908 | 0,5933 | 0,6633 |
| B1–E4a | 3.960 | 826 | 1.507 | 1.619 | 0,6049 | 0,6910 |
| B1–E4b | 3.063 | 1.723 | 1.477 | 1.649 | 0,6049 | 0,5738 |
| B1–E4c | 3.981 | 805 | 1.401 | 1.725 | 0,6049 | 0,6802 |
| B1–E4d | 3.972 | 814 | 552 | 2.574 | 0,6049 | 0,5718 |
| B1–E4e | 3.975 | 811 | 1.273 | 1.853 | 0,6049 | 0,6633 |
| B2–E4a | 3.920 | 815 | 1.547 | 1.630 | 0,5985 | 0,6910 |
| B2–E4b | 3.004 | 1.731 | 1.536 | 1.641 | 0,5985 | 0,5738 |
| B2–E4c | 3.941 | 794 | 1.441 | 1.736 | 0,5985 | 0,6802 |
| B2–E4d | 4.081 | 654 | 443 | 2.734 | 0,5985 | 0,5718 |
| B2–E4e | 3.969 | 766 | 1.279 | 1.898 | 0,5985 | 0,6633 |
| B3–E4a | 3.918 | 817 | 1.549 | 1.628 | 0,5985 | 0,6910 |
| B3–E4b | 2.957 | 1.778 | 1.583 | 1.594 | 0,5985 | 0,5738 |
| B3–E4c | 3.927 | 808 | 1.455 | 1.722 | 0,5985 | 0,6802 |
| B3–E4d | 4.186 | 549 | 338 | 2.839 | 0,5985 | 0,5718 |
| B3–E4e | 3.979 | 756 | 1.269 | 1.908 | 0,5985 | 0,6633 |
| B4–E4a | 4.050 | 912 | 1.417 | 1.533 | 0,6271 | 0,6910 |
| B4–E4b | 3.086 | 1.876 | 1.454 | 1.496 | 0,6271 | 0,5738 |
| B4–E4c | 4.059 | 903 | 1.323 | 1.627 | 0,6271 | 0,6802 |
| B4–E4d | 4.002 | 960 | 522 | 2.428 | 0,6271 | 0,5718 |
| B4–E4e | 4.071 | 891 | 1.177 | 1.773 | 0,6271 | 0,6633 |

---

## 3. Catatan PENTING: kenapa Kappa B2–E4c di slide/Bab 6 = 0,5323, bukan 0,4349?

- Di **slide dan Bab 6**, analisis konsistensi B2–E4c memakai **ambang tetap 0,5** untuk kedua model (skor ≥ 0,5 = FAKE). Hasilnya **Kappa 0,5323**.
- Di **tabel utama di atas**, keputusan memakai **ambang masing-masing model** (B2 = 0,4250, E4c = 0,3855). Hasilnya **Kappa 0,4349**.
- **Spearman tetap 0,6478 di dua versi**, karena Spearman hanya melihat urutan skor, tidak memakai ambang sama sekali.

**Kalau ditanya penguji, jawabannya kira-kira:**
> "Spearman 0,6478 tidak bergantung ambang. Kappa bergantung pada ambang yang dipakai untuk mengubah skor menjadi keputusan. Di Bab 6 saya memakai ambang 0,5 untuk kedua model sehingga Kappa 0,5323. Kalau memakai ambang terkalibrasi tiap model, Kappa-nya 0,4349. Dua-duanya masih kategori sedang, jadi kesimpulannya sama: kedua jalur sebagian sepakat, tapi tidak identik, sehingga jalur forensik membawa informasi yang berbeda."

### Tabel kedua: versi ambang 0,5 untuk semua pasangan

Format: **Spearman / Kappa** (Spearman sama persis dengan tabel utama, hanya Kappa yang berubah).

| Baseline \ Forensik | E4a | E4b | E4c | E4d | E4e |
|---|---|---|---|---|---|
| **B0** | 0,6115 / 0,5089 | 0,2489 / 0,1995 | 0,6418 / 0,5336 | 0,8026 / 0,7829 | 0,6858 / 0,5530 |
| **B1** | 0,6324 / 0,5962 | 0,2512 / 0,2501 | 0,6570 / 0,6145 | 0,7578 / 0,6708 | 0,6897 / 0,6237 |
| **B2** | 0,6182 / 0,5088 | 0,2476 / 0,1970 | **0,6478 / 0,5323** | 0,8053 / 0,7851 | 0,6910 / 0,5513 |
| **B3** | 0,6178 / 0,5082 | 0,2605 / 0,1798 | 0,6489 / 0,5297 | 0,8625 / 0,8334 | 0,7020 / 0,5502 |
| **B4** | 0,6481 / 0,6655 | 0,2332 / 0,2855 | 0,6699 / 0,6641 | 0,7324 / 0,5628 | 0,7172 / 0,6903 |

Jumlah 4 kategori versi ambang 0,5:

| Pasangan | Sama-sama benar | Hanya B benar | Hanya E benar | Sama-sama salah | Akurasi B | Akurasi E |
|---|---|---|---|---|---|---|
| B0–E4a | 4.461 | 536 | 1.338 | 1.577 | 0,6316 | 0,7329 |
| B0–E4b | 3.268 | 1.729 | 1.347 | 1.568 | 0,6316 | 0,5833 |
| B0–E4c | 4.464 | 533 | 1.250 | 1.665 | 0,6316 | 0,7222 |
| B0–E4d | 4.404 | 593 | 256 | 2.659 | 0,6316 | 0,5890 |
| B0–E4e | 4.490 | 507 | 1.185 | 1.730 | 0,6316 | 0,7173 |
| B1–E4a | 4.915 | 605 | 884 | 1.508 | 0,6977 | 0,7329 |
| B1–E4b | 3.666 | 1.854 | 949 | 1.443 | 0,6977 | 0,5833 |
| B1–E4c | 4.904 | 616 | 810 | 1.582 | 0,6977 | 0,7222 |
| B1–E4d | 4.453 | 1.067 | 207 | 2.185 | 0,6977 | 0,5890 |
| B1–E4e | 4.915 | 605 | 760 | 1.632 | 0,6977 | 0,7173 |
| B2–E4a | 4.463 | 542 | 1.336 | 1.571 | 0,6326 | 0,7329 |
| B2–E4b | 3.265 | 1.740 | 1.350 | 1.557 | 0,6326 | 0,5833 |
| B2–E4c | 4.464 | 541 | 1.250 | 1.657 | 0,6326 | 0,7222 |
| B2–E4d | 4.412 | 593 | 248 | 2.659 | 0,6326 | 0,5890 |
| B2–E4e | 4.489 | 516 | 1.186 | 1.721 | 0,6326 | 0,7173 |
| B3–E4a | 4.466 | 546 | 1.333 | 1.567 | 0,6335 | 0,7329 |
| B3–E4b | 3.236 | 1.776 | 1.379 | 1.521 | 0,6335 | 0,5833 |
| B3–E4c | 4.463 | 549 | 1.251 | 1.649 | 0,6335 | 0,7222 |
| B3–E4d | 4.510 | 502 | 150 | 2.750 | 0,6335 | 0,5890 |
| B3–E4e | 4.491 | 521 | 1.184 | 1.716 | 0,6335 | 0,7173 |
| B4–E4a | 5.289 | 681 | 510 | 1.432 | 0,7546 | 0,7329 |
| B4–E4b | 3.994 | 1.976 | 621 | 1.321 | 0,7546 | 0,5833 |
| B4–E4c | 5.241 | 729 | 473 | 1.469 | 0,7546 | 0,7222 |
| B4–E4d | 4.478 | 1.492 | 182 | 1.760 | 0,7546 | 0,5890 |
| B4–E4e | 5.285 | 685 | 390 | 1.552 | 0,7546 | 0,7173 |

---

## 4. Data eksternal: B4 vs E4e (n = 272 file)

> ⚠️ **Angka di bagian ini TIDAK ADA di skripsi.** Ini hitungan tambahan dari `validation_external_predictions.csv` (kolom `prob_fake_B4`, `prob_fake_E4e`, `pred_cal_*`, `pred_std_*`). Pakai hanya kalau ditanya.

| Ukuran | Nilai |
|---|---|
| Spearman (skor prob_fake) | 0,0690 (≈ 0,069) |
| Kappa, keputusan terkalibrasi (`pred_cal`) | -0,0032 (≈ −0,003) |
| Kappa, keputusan standar ambang 0,5 (`pred_std`) | 0,1372 (≈ 0,137) |
| Sama-sama benar | 116 |
| Hanya B4 benar | 68 |
| Hanya E4e benar | 39 |
| Sama-sama salah | 49 |

Artinya: di data luar, B4 dan E4e **hampir tidak sepakat sama sekali** (Spearman ~0, Kappa ~0). Keduanya sering benar di file yang berbeda (68 file hanya B4 benar, 39 file hanya E4e benar), jadi kedua jalur betul-betul melihat hal yang berbeda.

---

## 5. Kenapa yang dibahas di skripsi pasangan B2–E4c?

- Analisis konsistensi internal yang ada di repo (`evidence_consistency.csv`, Gambar 6.11) **memang dijalankan untuk pasangan B2–E4c**.
- Alasannya: **algoritmenya sama (SVM)**, jadi perbandingannya adil. Yang beda hanya fiturnya (baseline vs forensik), sehingga perbedaan keputusan bisa dikaitkan ke fitur, bukan ke jenis model.
- **Bukan karena B2–E4c pasangan dengan angka terbaik.** Dari tabel di atas terlihat B3–E4d justru lebih kompak. Kalau penguji tanya "kenapa tidak pilih yang paling tinggi?", jawabannya: tujuan analisis ini bukan mencari pasangan paling sepakat, tapi membandingkan dua jalur fitur dengan algoritme yang sama.

---

*Sumber data: `retrain_bersih/hasil_untuk_laptop/utterance_scores.csv` (split = test), `metrics.csv` (split = test, kolom `used_threshold`), `validation_external_predictions.csv`. Dihitung ulang dengan script Python tanpa scipy; nilai cocok dengan pengecekan B2–E4c, B4–E4e, B4–E4a, B3–E4d, B4–E4b.*
