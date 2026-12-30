"""
src/train_baseline.py
=====================
Pelatihan model baseline dan evidence-only pada fitur yang sudah diekstraksi.

Eksperimen wajib (dari panduan):
    B0: MFCC             + SVM RBF           -> baseline utama
    B1: LFCC             + SVM RBF           -> representasi linear
    B2: MFCC + LFCC      + SVM RBF           -> fusi spektral
    B3: MFCC + LFCC      + Random Forest     -> non-linear pohon
    B4: MFCC + LFCC      + XGBoost           -> boosting
    B5: MFCC + LFCC      + KNN/MLP           -> target tambahan

    E4a: Residual-only   + SVM/RF/XGBoost    -> ablation domain
    E4b: Modulation-only + SVM/RF/XGBoost    -> ablation domain
    E4c: Residual+Mod    + SVM/RF/XGBoost    -> evidence-only model

ATURAN:
    - Scaler HANYA difit pada training set
    - Threshold EER HANYA dihitung pada validation set
    - Model disimpan ke checkpoints/ beserta daftar fitur dan threshold

Cara pakai:
    python src/train_baseline.py [--config configs/baseline.yaml] [--lpc_order 16]
"""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd
from sklearn.pipeline import Pipeline
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.neighbors import KNeighborsClassifier
from sklearn.neural_network import MLPClassifier
from xgboost import XGBClassifier
from tqdm import tqdm
import time

sys.path.insert(0, str(Path(__file__).parent))

from reproducibility import load_config, set_seed
from metrics import compute_metrics, compute_eer, print_metrics, save_metrics


# ──────────────────────────────────────────────
# Feature group definitions
# ──────────────────────────────────────────────

#>> #DUAJALUR : Bukti dua jalur, kolom fiturnya dipisah
#>> Jalur akustik = mfcc + lfcc (280 fitur). Jalur forensik = res + mod (22 fitur).
#>> Tidak ada grup yang mencampur fitur akustik dengan forensik.
def get_feature_groups(df: pd.DataFrame, lpc_order: int = 16) -> dict[str, list[str]]:
    """
    Tentukan grup fitur berdasarkan prefix kolom.
    """
    all_cols = df.columns.tolist()

    mfcc_cols = [c for c in all_cols if c.startswith("mfcc_")]
    lfcc_cols = [c for c in all_cols if c.startswith("lfcc_")]
    res_cols  = [c for c in all_cols if c.startswith("res_") and f"_p{lpc_order}" in c]
    mod_cols  = [c for c in all_cols if c.startswith("mod_")]

    return {
        "mfcc":        mfcc_cols,
        "lfcc":        lfcc_cols,
        "mfcc_lfcc":   mfcc_cols + lfcc_cols,
        "residual":    res_cols,
        "modulation":  mod_cols,
        "evidence":    res_cols + mod_cols,
    }


# ──────────────────────────────────────────────
# Model factory
# ──────────────────────────────────────────────

def make_pipeline(model_type: str, cfg: dict, seed: int) -> Pipeline:
    """
    Buat sklearn Pipeline: Imputer -> Scaler -> Classifier.

    model_type: 'svm_rbf' | 'rf' | 'xgb' | 'knn' | 'mlp'
    """
    #>> #SVM : Pengaturan SVM
    #>> Kernel RBF, C = 10. class_weight="balanced" membantu saat jumlah Real dan Fake tidak sama.
    #>> Nilai C dan kernel sebenarnya dibaca dari konfigurasi; angka 10 bergantung konfigurasi eksperimen.
    if model_type == "svm_rbf":
        clf = SVC(
            C=cfg["svm_C"], kernel=cfg["svm_kernel"],
            probability=True, class_weight="balanced",
            random_state=seed,
            cache_size=2000,
        )
    #>> #RANDOMFOREST : Pengaturan Random Forest
    #>> 200 pohon keputusan, hasil akhirnya gabungan dari semua pohon.
    #>> Jumlah pohon dibaca dari konfigurasi, bukan ditetapkan langsung di fungsi ini.
    elif model_type == "rf":
        clf = RandomForestClassifier(
            n_estimators=cfg["rf_n_estimators"],
            max_depth=cfg["rf_max_depth"] or None,
            class_weight="balanced",
            random_state=seed, n_jobs=-1,
        )
    #>> #XGBOOST : Pengaturan XGBoost
    #>> 200 pohon, kedalaman 6, learning rate 0,05. Tiap pohon baru memperbaiki kesalahan pohon sebelumnya.
    #>> Semua angka tersebut berasal dari konfigurasi eksperimen dan bisa berubah jika config berubah.
    elif model_type == "xgb":
        clf = XGBClassifier(
            n_estimators=cfg["xgb_n_estimators"],
            max_depth=cfg["xgb_max_depth"],
            learning_rate=cfg["xgb_learning_rate"],
            eval_metric="logloss",
            random_state=seed, n_jobs=-1,
            verbosity=0,
        )
    elif model_type == "knn":
        clf = KNeighborsClassifier(n_neighbors=5, n_jobs=-1)
    elif model_type == "mlp":
        clf = MLPClassifier(
            hidden_layer_sizes=(256, 128),
            max_iter=300,
            random_state=seed,
        )
    else:
        raise ValueError(f"Unknown model_type: {model_type}")

    #>> #SCALER : Nilai kosong diisi, skala fitur disamakan
    #>> Nilai kosong diisi median, lalu fitur diubah ke rata-rata 0 dan simpangan baku 1.
    #>> Median dan skalanya dihitung dari data train saja.
    return Pipeline([
        ("imputer", SimpleImputer(strategy="median")),
        ("scaler",  StandardScaler()),
        ("clf",     clf),
    ])


# ──────────────────────────────────────────────
# Train + evaluate single experiment
# ──────────────────────────────────────────────

def run_experiment(
    experiment_id: str,
    feature_group: str,
    model_type: str,
    df_train: pd.DataFrame,
    df_val: pd.DataFrame,
    df_test: pd.DataFrame,
    feature_cols: list[str],
    cfg: dict,
    seed: int,
    out_scores: str = "results/utterance_scores.csv",
    out_checkpoints: str = "checkpoints",
    out_metrics: str = "results/metrics.csv",
    duration: str = None,
) -> dict:
    """
    Latih satu model, evaluasi pada val dan test, simpan ke disk.

    Returns metrik validation sebagai dict.
    """
    print(f"\n[train] Experiment {experiment_id}: features={feature_group}, model={model_type}, seed={seed}")

    if not feature_cols:
        print(f"  [SKIP] Tidak ada fitur untuk grup '{feature_group}'")
        return {}

    X_train = df_train[feature_cols].values
    y_train = df_train["label"].values
    X_val   = df_val[feature_cols].values
    y_val   = df_val["label"].values
    X_test  = df_test[feature_cols].values
    y_test  = df_test["label"].values

    #>> #TRAINING : Model dilatih di sini
    #>> pipeline.fit = proses belajar. Yang dipakai cuma data train (70%).
    #>> Imputer dan scaler juga ikut fit hanya pada train; validation/test hanya ditransformasi.
    # Latih model
    pipeline = make_pipeline(model_type, cfg, seed=seed)
    #>> Imputer dan scaler juga fit hanya pada train agar statistik test tidak bocor.
    pipeline.fit(X_train, y_train)

    #>> #SKOR : Model memberi skor
    #>> Skor 0 sampai 1, makin besar makin mirip Fake. Di tahap ini model tidak belajar lagi.
    # Skor pada validation dan test
    score_val  = pipeline.predict_proba(X_val)[:, 1]
    score_test = pipeline.predict_proba(X_test)[:, 1]

    #>> #VALIDASI : Ambang dicari dari data validasi
    #>> Ambang = batas skor antara Real dan Fake, diambil dari titik EER di data validasi (15%).
    #>> Contoh: B4 = 0,3714 dan E4a = 0,3773. Data uji tidak dipakai untuk mencari ambang.
    # Threshold dari validation set SAJA
    _, val_threshold = compute_eer(y_val, score_val)

    # Metrik
    m_val  = compute_metrics(y_val,  score_val,  threshold=val_threshold,
                              split="validation", model_id=experiment_id, seed=seed)
    #>> #TESTING : Akurasi uji internal dihitung
    #>> Skor data uji (15%, 7.912 potongan) dibandingkan dengan ambang dari validasi.
    #>> Hasil: B4 = 62,70% dan E4a = 69,11%. Rumus akurasinya ada di file 09.
    m_test = compute_metrics(y_test, score_test, threshold=val_threshold,
                              split="test",       model_id=experiment_id, seed=seed)

    print_metrics(m_val)
    print_metrics(m_test)

    # Simpan metrik
    save_metrics([m_val, m_test], out_metrics)

    # Simpan skor per utterance (untuk konsistensi analysis)
    score_col = f"score_{experiment_id}"
    rows_val  = df_val[["utterance_id", "speaker_id", "label"]].copy()
    rows_val[score_col] = score_val
    rows_val["split"]   = "validation"

    rows_test = df_test[["utterance_id", "speaker_id", "label"]].copy()
    rows_test[score_col] = score_test
    rows_test["split"]   = "test"

    scores_df = pd.concat([rows_val, rows_test], ignore_index=True)

    out_scores_path = Path(out_scores)
    out_scores_path.parent.mkdir(parents=True, exist_ok=True)
    if out_scores_path.exists():
        existing = pd.read_csv(str(out_scores_path))
        if score_col not in existing.columns:
            scores_df_merge = existing.merge(
                scores_df[["utterance_id", "split", score_col]],
                on=["utterance_id", "split"], how="left"
            )
            scores_df_merge.to_csv(str(out_scores_path), index=False)
    else:
        scores_df.to_csv(str(out_scores_path), index=False)

    #>> #SIMPANMODEL : Model dan ambangnya disimpan
    #>> File .joblib ini yang nanti dibuka lagi untuk uji eksternal.
    # Simpan model ke checkpoints
    ckpt_dir = Path(out_checkpoints)
    ckpt_dir.mkdir(parents=True, exist_ok=True)
    ckpt = {
        "model":         pipeline,
        "features":      feature_cols,
        "feature_group": feature_group,
        "model_type":    model_type,
        "seed":          seed,
        "val_threshold": val_threshold,
        "experiment_id": experiment_id,
    }
    dur_str = f"_{duration}" if duration else ""
    ckpt_path = ckpt_dir / f"{experiment_id}{dur_str}_seed{seed}.joblib"
    joblib.dump(ckpt, str(ckpt_path))
    print(f"  Saved model -> {ckpt_path}")

    return m_val


# ──────────────────────────────────────────────
# Main: jalankan semua eksperimen
# ──────────────────────────────────────────────

def train_all(
    results_dir: str = "results",
    config_path: str = "configs/baseline.yaml",
    lpc_order: int = 16,
    smoke_test: bool = False,
    duration: str = None,
) -> None:
    proj_root = Path(__file__).resolve().parent.parent
    if not Path(config_path).exists() and (proj_root / config_path).exists():
        config_path = str(proj_root / config_path)
    if not Path(results_dir).exists() and (proj_root / results_dir).exists():
        results_dir = str(proj_root / results_dir)
    out_checkpoints_dir = str(proj_root / "checkpoints")

    cfg = load_config(config_path)

    suffix = f"_p{lpc_order}" if lpc_order != 16 else ""

    dur_suffix = f"_{duration}" if duration else ""
    # Load fitur
    train_csv = Path(results_dir) / f"features{suffix}{dur_suffix}_train.csv"
    val_csv   = Path(results_dir) / f"features{suffix}{dur_suffix}_validation.csv"
    test_csv  = Path(results_dir) / f"features{suffix}{dur_suffix}_test.csv"

    for p in [train_csv, val_csv, test_csv]:
        if not p.exists():
            raise FileNotFoundError(f"Feature CSV tidak ditemukan: {p}. Jalankan extract_features.py lebih dulu.")

    df_train = pd.read_csv(train_csv, sep=None, engine='python')
    df_val   = pd.read_csv(val_csv, sep=None, engine='python')
    df_test  = pd.read_csv(test_csv, sep=None, engine='python')

    if smoke_test:
        df_train = df_train.head(50).copy()
        df_val   = df_val.head(20).copy()
        df_test  = df_test.head(20).copy()
        print("[train] Smoke test mode")

    seeds = cfg["seeds"]
    feat_groups = get_feature_groups(df_train, lpc_order=lpc_order)

    #>> #DAFTARMODEL : Daftar 10 model
    #>> B0-B4 = jalur akustik. E4a-E4e = jalur forensik.
    #>> Ablasi membandingkan kelompok fitur/model berbeda; perbandingan yang menjaga algoritme
    #>> sama lebih tepat untuk membahas pengaruh kelompok fitur saja.
    #>> Isi tiap baris: nama model, grup fitur, algoritme.
    # Daftar eksperimen wajib (panduan Tabel Baseline)
    #>> Untuk membahas pengaruh fitur, bandingkan model dengan algoritme yang sama.
    #>> Hyperparameter dibaca dari config; angka komentar berlaku untuk config eksperimen.
    experiments = [
        # (id, feature_group, model_type)
        ("B0", "mfcc",      "svm_rbf"),
        ("B1", "lfcc",      "svm_rbf"),
        ("B2", "mfcc_lfcc", "svm_rbf"),
        ("B3", "mfcc_lfcc", "rf"),
        ("B4", "mfcc_lfcc", "xgb"),
        # Evidence-only (ablation E4)
        ("E4a", "residual",   "svm_rbf"),
        ("E4b", "modulation", "svm_rbf"),
        ("E4c", "evidence",   "svm_rbf"),
        ("E4d", "evidence",   "rf"),
        ("E4e", "evidence",   "xgb"),
    ]

    all_metrics = []
    pbar = tqdm(experiments, desc="Total Progress Training", unit="model")
    for exp_id, fg, mt in pbar:
        pbar.set_description(f"Pelatihan [{exp_id}] ({fg} - {mt})")
        feat_cols = feat_groups.get(fg, [])
        for seed in seeds:
            set_seed(seed)
            print(f"\n>>> [{exp_id}] Memulai pelatihan model {mt.upper()} pada fitur '{fg}' ({len(feat_cols)} dimensi, {len(df_train)} sampel)...", flush=True)
            t_start = time.time()
            m = run_experiment(
                experiment_id   = f"{exp_id}",
                feature_group   = fg,
                model_type      = mt,
                df_train        = df_train,
                df_val          = df_val,
                df_test         = df_test,
                feature_cols    = feat_cols,
                cfg             = cfg,
                seed            = seed,
                duration        = duration,
                out_scores      = f"{results_dir}/utterance_scores{suffix}{dur_suffix}.csv",
                out_checkpoints = out_checkpoints_dir,
                out_metrics     = f"{results_dir}/metrics{suffix}{dur_suffix}.csv",
            )
            t_dur = time.time() - t_start
            print(f">>> [{exp_id}] Pelatihan selesai dalam {t_dur:.1f} detik ({t_dur/60:.2f} menit).\n", flush=True)
            all_metrics.append(m)

    print("\n[train_baseline] All experiments completed.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Train baseline and evidence models")
    parser.add_argument("--results_dir", default="results")
    parser.add_argument("--config",      default="configs/baseline.yaml")
    parser.add_argument("--lpc_order",   type=int, default=16, choices=[12, 16, 20])
    parser.add_argument("--smoke_test",  action="store_true")
    args = parser.parse_args()

    train_all(
        results_dir = args.results_dir,
        config_path = args.config,
        lpc_order   = args.lpc_order,
        smoke_test  = args.smoke_test,
    )
