import json
import logging
import sys
import time
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

# Logging progress ke stderr menggunakan module logging
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s [%(levelname)s] %(message)s",
    stream=sys.stderr,
)
logger = logging.getLogger(__name__)

# Konfigurasi Direktori & Path
RAW_DIR = Path("data/raw")
RAW_DIR.mkdir(parents=True, exist_ok=True)
RAW_FILE = RAW_DIR / "investasi_raw.jsonl"

TARGET_URL = "https://data.bkpm.go.id/data"
DATASET_PARENT_ID = "15605157-8247-4bef-b387-0b23719fe976"
NUM_COLUMNS = 14


def create_session_with_retries():
  session = requests.Session()
  # Retry dengan exponential backoff pada error network dan 5xx (tidak retry pada 404)
  retries = Retry(
      total=5,
      backoff_factor=1,
      status_forcelist=[429, 500, 502, 503, 504],
      raise_on_status=False,
  )
  adapter = HTTPAdapter(max_retries=retries)
  session.mount("https://", adapter)
  session.mount("http://", adapter)
  return session

def build_params(start, length, draw):
  """Bangun query params persis seperti request DataTables asli dari browser."""
  params = {
      "draw": draw,
      "order[0][column]": 0,
      "order[0][dir]": "asc",
      "start": start,
      "length": length,
      "search[value]": "",
      "search[regex]": "false",
      "dataset_detail_parent_id": DATASET_PARENT_ID,
      "_": int(time.time()*1000),
  }
  for i in range(NUM_COLUMNS):
    params[f"columns[{i}][data]"] = "function"
    params[f"columns[{i}][name]"] = ""
    params[f"columns[{i}][searchable]"] = "true"
    params[f"columns[{i}][orderable]"] = "true"
    params[f"columns[{i}][search][value]"] = ""
    params[f"columns[{i}][search][regex]"] = "false"
  return params

def clean_row(row):
  """Bersihkan BOM (\\ufeff) yang menempel di key kolom pertama."""
  cleaned = {}
  for key, value in row.items():
    clean_key = key.lstrip("\ufeff")
    cleaned[clean_key] = value
  return cleaned

def run_scraper():
  session = create_session_with_retries()
  headers = {
      "User-Agent": (
          "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML,"
          " like Gecko) Chrome/120.0.0.0 Safari/537.36"
      )
  }

  page_size = 1000  # Ukuran halaman yang dipilih (seimbang antara payload dan jumlah request)
  start = 0
  draw = 1
  total_records = None
  collected_rows = 0

  # Resumability - Hitung baris yang sudah ada jika script dijalankan ulang
  if RAW_FILE.exists():
    with open(RAW_FILE, "r", encoding="utf-8") as f:
      for line in f:
        if line.strip():
          collected_rows += 1
    logger.info(
        f"Melanjutkan dari cache lokal: {collected_rows} baris sudah"
        " tersimpan."
    )
    offset = collected_rows

  logger.info("Memulai proses scraping data BKPM...")
  
  previous_batch_signature = None

  while True:
    params = build_params(start=start, length=page_size, draw=draw)
 
    try:
      response = session.get(
          TARGET_URL, headers=headers, params=params, timeout=10
      )
 
      if response.status_code == 404:
        logger.error(
            "Endpoint tidak ditemukan (404). Periksa kembali URL target."
        )
        break
 
      response.raise_for_status()
 
      try:
        data = response.json()
      except json.JSONDecodeError as e:
        logger.error(
            f"Gagal parsing JSON pada start={start}. Kemungkinan server"
            f" mengembalikan HTML/error page, bukan JSON. Detail: {e}"
        )
        logger.error(f"Cuplikan respons: {response.text[:300]!r}")
        break
 
      rows = data.get("data", [])
      total_records = data.get("recordsTotal", total_records)
 
      if not isinstance(rows, list):
        logger.error(
            f"Struktur 'data' tidak sesuai ekspektasi (bukan list): {type(rows)}"
        )
        break
 
      if not rows:
        logger.info("Tidak ada data lagi yang dikembalikan oleh server.")
        break
 
      # Deteksi infinite loop: bandingkan record pertama batch ini dengan batch sebelumnya
      batch_signature = json.dumps(rows[0], sort_keys=True)
      if batch_signature == previous_batch_signature:
        logger.error(
            f"Terdeteksi data duplikat pada start={start} (server tampaknya"
            " mengabaikan parameter pagination). Menghentikan scraping untuk"
            " mencegah data ganda."
        )
        break
      previous_batch_signature = batch_signature
 
      # Output raw records (setelah dibersihkan dari BOM di key) ke investasi_raw.jsonl
      with open(RAW_FILE, "a", encoding="utf-8") as f:
        for row in rows:
          f.write(json.dumps(clean_row(row), ensure_ascii=False) + "\n")
          collected_rows += 1
 
      logger.info(
          f"Berhasil mengunduh start {start} - {start + len(rows)}"
          f" (Total terkumpul: {collected_rows} / {total_records})"
      )
 
      # Rate-limit antar request (jeda 1 detik agar ramah pada server)
      time.sleep(1.0)
 
      start += len(rows)
      draw += 1
 
      if total_records and collected_rows >= total_records:
        break
 
    except requests.exceptions.RequestException as e:
      logger.error(f"Gagal melakukan request pada start={start}: {e}")
      break
 
  # Verifikasi total data (Fail loudly jika jumlah tidak sesuai)
  if total_records is not None:
    if collected_rows == total_records:
      logger.info(
          f"VERIFIKASI SUKSES: Semua {collected_rows} baris data berhasil"
          " diunduh."
      )
    else:
      raise AssertionError(
          f"GAGAL VERIFIKASI: Jumlah baris terkumpul ({collected_rows})"
          f" tidak sama dengan total server ({total_records})."
      )
  else:
    logger.warning(
        "Total record dari server tidak terdeteksi secara otomatis, verifikasi"
        " otomatis dilewati."
    )
 
 
if __name__ == "__main__":
  run_scraper()
 