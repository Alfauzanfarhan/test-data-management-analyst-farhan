import json
import re
from pathlib import Path
import pandas as pd

RAW_FILE = Path("data/raw/investasi_raw.jsonl")
CLEAN_DIR = Path("data/clean")
CLEAN_DIR.mkdir(parents=True, exist_ok=True)
CLEAN_FILE = CLEAN_DIR / "investasi_clean.parquet"


def parse_indo_number(val):
  if val is None or val == "" or pd.isna(val):
    return 0.0
  if isinstance(val, (int, float)):
    return float(val)

  val_str = str(val).strip()
  # Hilangkan titik (ribuan), ganti koma (desimal) dengan titik
  val_str = val_str.replace(".", "").replace(",", ".")
  try:
    return float(val_str)
  except ValueError:
    return 0.0


def extract_kbli(text):
  if not text or pd.isna(text):
    return None, None, None
  # Pola regex untuk menangkap (KODE-VERSI) Nama
  match = re.match(r"\((\d+)-(\d{4})\)\s*(.*)", str(text).strip())
  if match:
    kode, versi, nama = match.groups()
    return kode, versi, nama.strip()
  return None, None, str(text).strip()


def run_transformation():
  rows = []
  with open(RAW_FILE, "r", encoding="utf-8") as f:
    for line in f:
      if line.strip():
        data = json.loads(line)
        # Bersihkan BOM dari key kolom
        cleaned_row = {k.lstrip("\ufeff"): v for k, v in data.items()}
        rows.append(cleaned_row)

  df = pd.DataFrame(rows)

  # Konversi Tipe Data & Angka
  df["investasi_rp_juta"] = df["investasi_rp_juta"].apply(parse_indo_number)
  df["investasi_us_ribu"] = df["investasi_us_ribu"].apply(parse_indo_number)

  # TKI integer
  df["tki"] = pd.to_numeric(df["tki"], errors="coerce").fillna(0).astype(int)

  # Ekstraksi KBLI
  kbli_extracted = df["deskripsi_kbli_2digit"].apply(extract_kbli)
  df["kbli_kode"] = [x[0] for x in kbli_extracted]
  df["kbli_versi"] = [x[1] for x in kbli_extracted]
  df["kbli_nama"] = [x[2] for x in kbli_extracted]

  # Normalisasi Wilayah
  df["provinsi"] = (
      df["provinsi"].astype(str).str.strip().str.title()
  )  # atau upper sesuai kebutuhan
  df["kabupaten_kota"] = df["kabupaten_kota"].astype(str).str.strip().str.title()

  # Flagging is_suspect (Tanpa Hapus)
  is_neg = (df["investasi_rp_juta"] < 0) | (df["investasi_us_ribu"] < 0)
  is_zero = (df["investasi_rp_juta"] == 0) & (df["investasi_us_ribu"] == 0)
  is_no_prov = (
      df["provinsi"].isin(["", "Nan", "None"]) | df["provinsi"].isnull()
  )
  is_bad_kbli = df["kbli_kode"].isnull()

  df["is_suspect"] = is_neg | is_zero | is_no_prov | is_bad_kbli
  
  total_triliun = df["investasi_rp_juta"].sum() / 1_000_000
  print(f"[Sanity Check] Grand Total Investasi: Rp {total_triliun:.2f} Triliun")

  # Simpan ke format parquet
  df.to_parquet(CLEAN_FILE, index=False)
  print(
      f"Transformasi selesai. Data bersih berhasil disimpan ke:\n"
      f" - {CLEAN_FILE}\n"
      f"Total baris diproses: {len(df)}"
  )

if __name__ == "__main__":
  run_transformation()