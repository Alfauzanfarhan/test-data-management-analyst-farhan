import json
import logging
import sys
import time
from pathlib import Path
import requests
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(message)s", stream=sys.stderr)
logger = logging.getLogger(__name__)

RAW_DIR = Path("data/raw")
RAW_FILE = RAW_DIR / "investasi_raw.jsonl"
TARGET_URL = "https://data.bkpm.go.id/data"
DATASET_PARENT_ID = "15605157-8247-4bef-b387-0b23719fe976"

def get_session():
    session = requests.Session()
    retries = Retry(total=5, backoff_factor=1, status_forcelist=[429, 500, 502, 503, 504], raise_on_status=False)
    adapter = HTTPAdapter(max_retries=retries)
    session.mount("https://", adapter)
    session.mount("http://", adapter)
    return session

def run_scraper():
    session = get_session()
    headers = {"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"}
    page_size, collected_rows = 1000, 0

    if RAW_FILE.exists():
        with open(RAW_FILE, "r", encoding="utf-8") as f:
            collected_rows = sum(1 for line in f if line.strip())
        logger.info(f"Melanjutkan dari cache lokal: {collected_rows} baris sudah tersimpan.")

    start, draw = collected_rows, (collected_rows // page_size) + 1
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    total_records, prev_sig = None, None

    while True:
        params = {
            "draw": draw, "order[0][column]": 0, "order[0][dir]": "asc",
            "start": start, "length": page_size, "search[value]": "", "search[regex]": "false",
            "dataset_detail_parent_id": DATASET_PARENT_ID, "_": int(time.time() * 1000)
        }
        try:
            res = session.get(TARGET_URL, headers=headers, params=params, timeout=10)
            if res.status_code == 404:
                logger.error("Endpoint 404.")
                break
            res.raise_for_status()
            
            data = res.json()
            rows, total_records = data.get("data", []), data.get("recordsTotal", total_records)
            if not rows: break

            sig = json.dumps(rows[0], sort_keys=True)
            if sig == prev_sig:
                logger.error("Terdeteksi duplikat, menghentikan loop.")
                break
            prev_sig = sig

            with open(RAW_FILE, "a", encoding="utf-8") as f:
                for row in rows:
                    cleaned = {k.lstrip("\ufeff"): v for k, v in row.items()}
                    f.write(json.dumps(cleaned, ensure_ascii=False) + "\n")
                    collected_rows += 1

            logger.info(f"Berhasil mengunduh start {start}-{start + len(rows)} (Total: {collected_rows}/{total_records})")
            time.sleep(1.0)
            start, draw = start + len(rows), draw + 1

            if total_records and collected_rows >= total_records: break
        except requests.exceptions.RequestException as e:
            logger.error(f"Request error pada start={start}: {e}")
            break

    if total_records is not None:
        if collected_rows == total_records:
            logger.info(f"VERIFIKASI SUKSES: {collected_rows} baris.")
        else:
            raise AssertionError(f"GAGAL VERIFIKASI: Terkumpul {collected_rows}, ekspektasi {total_records}.")

if __name__ == "__main__":
    run_scraper()