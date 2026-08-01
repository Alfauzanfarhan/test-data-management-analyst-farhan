from pathlib import Path
import pandas as pd

# Path konfigurasi
CLEAN_FILE = Path("data/clean/investasi_clean.parquet") 
MART_DIR = Path("data/marts")
MART_DIR.mkdir(parents=True, exist_ok=True)

# Mapping sederhana untuk Wilayah Pulau & Kategori Jawa / Luar Jawa
JAWA_PROVINCES = [
    "Dki Jakarta",
    "Jawa Barat",
    "Jawa Tengah",
    "Di Yogyakarta",
    "Jawa Timur",
    "Banten",
]


def get_island_group(prov):
  prov = str(prov).strip().title()
  if prov in JAWA_PROVINCES:
    return "Jawa"
  sumatera = [
      "Aceh",
      "Sumatera Utara",
      "Sumatera Barat",
      "Riau",
      "Jambi",
      "Sumatera Selatan",
      "Bengkulu",
      "Lampung",
      "Kepulauan Bangka Belitung",
      "Kepulauan Riau",
  ]
  if prov in sumatera:
    return "Sumatera"
  return "Luar Jawa Lainnya"


def get_jawa_luar_jawa(prov):
  prov = str(prov).strip().title()
  return "Jawa" if prov in JAWA_PROVINCES else "Luar Jawa"


def run_aggregations():
  if not CLEAN_FILE.exists():
    print(
        f"File {CLEAN_FILE} tidak ditemukan. Jalankan transform.py terlebih"
        " dahulu."
    )
    return

  # Membaca data bersih
  if CLEAN_FILE.suffix == ".parquet":
    df = pd.read_parquet(CLEAN_FILE)
  else:
    df = pd.read_csv(CLEAN_FILE)

  # Tambahkan kolom bantu wilayah jika belum ada
  df["pulau"] = df["provinsi"].apply(get_island_group)
  df["jawa_luar_jawa"] = df["provinsi"].apply(get_jawa_luar_jawa)

  # Hitung Grand Total Nasional untuk Self-Check & Percentage Share
  national_rp = df["investasi_rp_juta"].sum()
  national_us = df["investasi_us_ribu"].sum()
  national_tki = df["tki"].sum()

  def aggregate_and_save(group_cols, output_filename, extra_cols=None):
    if extra_cols is None:
      extra_cols = []

    cols_to_groupby = group_cols + extra_cols
    agg_df = (
        df.groupby(cols_to_groupby, dropna=False)
        .agg(
            total_investasi_rp_juta=("investasi_rp_juta", "sum"),
            total_investasi_us_ribu=("investasi_us_ribu", "sum"),
            total_tki=("tki", "sum"),
            row_count=("investasi_rp_juta", "count"),
        )
        .reset_index()
    )

    # Percentage share terhadap nasional
    agg_df["percentage_share"] = (
        agg_df["total_investasi_rp_juta"] / national_rp
    ) * 100

    # Sort descending berdasarkan Rupiah investment
    agg_df = agg_df.sort_values(
        by="total_investasi_rp_juta", ascending=False
    ).reset_index(drop=True)

    # Self-Check Rekonsiliasi (Assertion)
    sum_grouped = agg_df["total_investasi_rp_juta"].sum()
    assert (
        abs(sum_grouped - national_rp) < 1.0
    ), f"GAGAL REKONSILIASI pada {output_filename}: Total group ({sum_grouped}) tidak sama dengan national ({national_rp})!"

    # Simpan ke CSV di folder marts
    output_path = MART_DIR / output_filename
    agg_df.to_csv(output_path, index=False, encoding="utf-8")
    print(f"Berhasil membuat & merekonsiliasi: {output_path}")
    return agg_df

  # By KBLI
  aggregate_and_save(
      group_cols=["kbli_kode"],
      output_filename="agg_kbli.csv",
      extra_cols=["kbli_nama"],
  )

  # By Wilayah
  aggregate_and_save(
      group_cols=["provinsi"], output_filename="agg_provinsi.csv"
  )
  aggregate_and_save(group_cols=["pulau"], output_filename="agg_pulau.csv")
  aggregate_and_save(
      group_cols=["jawa_luar_jawa"], output_filename="agg_jawa_luar_jawa.csv"
  )

  # KBLI x Wilayah
  agg_kbli_prov = aggregate_and_save(
      group_cols=["kbli_kode", "provinsi"],
      output_filename="agg_kbli_provinsi.csv",
      extra_cols=["kbli_nama"],
  )

  # Split by Investment Status (PMA vs PMDN)
  status_col = (
      "status" if "status" in df.columns else "status_penanaman_modal"
  )
  if status_col in df.columns:
    aggregate_and_save(
        group_cols=["kbli_kode", status_col],
        output_filename="agg_kbli_status.csv",
        extra_cols=["kbli_nama"],
    )

  print("Seluruh proses agregasi dan self-check rekonsiliasi sukses dilewati!")


if __name__ == "__main__":
  run_aggregations()