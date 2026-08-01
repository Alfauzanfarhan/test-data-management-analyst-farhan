import json
from pathlib import Path
import pandas as pd
import pytest

import sys
from pathlib import Path

# Memasukkan direktori utama proyek ke dalam jalur pencarian Python
sys.path.append(str(Path(__file__).resolve().parent.parent))

from transform import extract_kbli, parse_indo_number  # Sekarang pasti terbaca!

# Impor fungsi yang mau kita test dari script transform.py kamu
from transform import extract_kbli, parse_indo_number


# 1. TEST INDONESIAN NUMBER PARSING (Paling Penting!)
@pytest.mark.parametrize(
    "input_val, expected",
    [
        ("509,574338", 509.574338),  # Titik ribuan, koma desimal
        ("1.234,56", 1234.56),  # Format ribuan standar Indonesia
        ("0", 0.0),  # Angka nol
        ("", 0.0),  # String kosong
        (None, 0.0),  # Nilai None / Null
        ("teks_rusak_abc", 0.0),  # Malformed value (harus aman, jadi 0.0)
    ],
)
def test_parse_indo_number(input_val, expected):
  assert parse_indo_number(input_val) == expected


# 2. TEST EKSTRAKSI KBLI
@pytest.mark.parametrize(
    "input_text, expected_code, expected_ver, expected_name",
    [
        (
            "(24-2020) Industri Logam Dasar",
            "24",
            "2020",
            "Industri Logam Dasar",
        ),
        ("(07-2020) Pertambangan Bijih Logam", "07", "2020", "Pertambangan Bijih Logam"),
        (
            "Format Salah Tanpa Kurung",
            None,
            None,
            "Format Salah Tanpa Kurung",
        ),  # Malformed pattern
    ],
)
def test_extract_kbli(input_text, expected_code, expected_ver, expected_name):
  code, ver, name = extract_kbli(input_text)
  assert code == expected_code
  assert ver == expected_ver
  assert name == expected_name


# 3. TEST BOM / HIDDEN CHARACTER HANDLING
def test_hidden_character_bom():
  # Mensimulasikan nama kolom yang tercemar karakter tersembunyi \ufeff di depannya
  raw_dict = {"\ufeffperiode": "2026-Q2", "provinsi": "DKI Jakarta"}

  # Logika pembersihan BOM seperti di transform.py
  cleaned_row = {k.lstrip("\ufeff"): v for k, v in raw_dict.items()}

  # Pastikan kunci 'periode' bisa diakses tanpa KeyError
  assert "periode" in cleaned_row
  assert cleaned_row["periode"] == "2026-Q2"


# 4. TEST LOGIKA IS_SUSPECT
def test_is_suspect_logic():
  # Kasus A: Data normal (tidak suspek)
  df_normal = pd.DataFrame(
      {
          "investasi_rp_juta": [1000.0],
          "investasi_us_ribu": [50.0],
          "provinsi": ["Jawa Barat"],
          "kbli_kode": ["24"],
      }
  )

  is_neg = (df_normal["investasi_rp_juta"] < 0) | (
      df_normal["investasi_us_ribu"] < 0
  )
  is_zero = (df_normal["investasi_rp_juta"] == 0) & (
      df_normal["investasi_us_ribu"] == 0
  )
  is_no_prov = (
      df_normal["provinsi"].isin(["", "Nan", "None"])
      | df_normal["provinsi"].isnull()
  )
  is_bad_kbli = df_normal["kbli_kode"].isnull()
  is_suspect = is_neg | is_zero | is_no_prov | is_bad_kbli

  assert is_suspect.iloc[0] == False  # Harus False karena data sehat

  # Kasus B: Data suspek (investasi nol semua)
  df_suspect = pd.DataFrame(
      {
          "investasi_rp_juta": [0.0],
          "investasi_us_ribu": [0.0],
          "provinsi": [""],
          "kbli_kode": [None],
      }
  )
  is_neg_s = (df_suspect["investasi_rp_juta"] < 0) | (
      df_suspect["investasi_us_ribu"] < 0
  )
  is_zero_s = (df_suspect["investasi_rp_juta"] == 0) & (
      df_suspect["investasi_us_ribu"] == 0
  )
  is_no_prov_s = (
      df_suspect["provinsi"].isin(["", "Nan", "None"])
      | df_suspect["provinsi"].isnull()
  )
  is_bad_kbli_s = df_suspect["kbli_kode"].isnull()
  is_suspect_res = is_neg_s | is_zero_s | is_no_prov_s | is_bad_kbli_s

  assert is_suspect_res.iloc[0] == True  # Harus True karena bermasalah


# 5. TEST OFFLINE FIXTURE (Membaca file JSON kecil statis)
def test_offline_fixture(tmp_path):
  # Membuat data fixture kecil berisi 1 baris data tiruan secara lokal
  fixture_data = {
      "\ufeffperiode": "2026",
      "provinsi": "Jawa Timur",
      "kabupaten_kota": "Surabaya",
      "deskripsi_kbli_2digit": "(10-2020) Industri Makanan",
      "investasi_rp_juta": "150,500000",
      "investasi_us_ribu": "10,2",
      "tki": "25",
  }

  fixture_file = tmp_path / "fixture_data.jsonl"
  with open(fixture_file, "w", encoding="utf-8") as f:
    f.write(json.dumps(fixture_data) + "\n")

  # Membaca dan menguji apakah file lokal ini bisa diproses tanpa internet
  with open(fixture_file, "r", encoding="utf-8") as f:
    line = f.readline()
    data = json.loads(line)
    cleaned = {k.lstrip("\ufeff"): v for k, v in data.items()}

    # Cek apakah parser angka berjalan pada fixture ini
    val_rp = parse_indo_number(cleaned["investasi_rp_juta"])
    assert val_rp == 150.5
    assert cleaned["provinsi"] == "Jawa Timur"