import os
import time
import csv
import requests
from datetime import datetime, timedelta
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry

COMPONENT = "streamlit"
START_DATE = datetime(2020, 1, 1)
END_DATE = datetime(2026, 12, 31)
OUTPUT_CSV = "streamlit_vulnerabilities.csv"
API_KEY = os.getenv("NVD_API_KEY", "")

def build_session():
    session = requests.Session()
    retry = Retry(
        total=5,
        backoff_factor=2.0,
        status_forcelist=[429, 500, 502, 503, 504],
        allowed_methods=["GET"],
        respect_retry_after_header=True
    )
    adapter = HTTPAdapter(max_retries=retry)
    session.mount("https://", adapter)
    return session

session = build_session()

def fetch_nvd_interval(start, end):
    print(f"[*] Запрос NVD: {start.date()} — {end.date()}...")
    url = "https://services.nvd.nist.gov/rest/json/cves/2.0"
    headers = {}
    if API_KEY:
        headers["apiKey"] = API_KEY

    params = {
        "keywordSearch": COMPONENT,
        "pubStartDate": start.strftime("%Y-%m-%dT%H:%M:%S.000+00:00"),
        "pubEndDate": end.strftime("%Y-%m-%dT%H:%M:%S.999+00:00"),
        "resultsPerPage": 2000
    }

    try:
        response = session.get(url, headers=headers, params=params, timeout=60)
        response.raise_for_status()
        return response.json().get("vulnerabilities", [])
    except Exception as e:
        print(f"    [!] Ошибка за интервал {start.date()}—{end.date()}: {e}")
        return []

def fetch_epss(cve_id):
    url = f"https://api.first.org/data/v1/epss?cve={cve_id}"
    try:
        res = session.get(url, timeout=15).json()
        if res.get("data"):
            d = res["data"][0]
            return d.get("epss", ""), d.get("percentile", "")
    except:
        pass
    return "", ""

def parse_cvss(cve_data):
    metrics = cve_data.get("metrics", {})
    cvss31_nvd = cvss31_cna = cwe = cwe_source = ""
    if "cvssMetricV31" in metrics:
        for m in metrics["cvssMetricV31"]:
            if m.get("type") == "Primary":
                base = m.get("cvssData", {}).get("baseScore", "")
                vec = m.get("cvssData", {}).get("vectorString", "")
                cvss31_nvd = f"{base} ({vec})" if vec else base
    if "cvssMetricV30" in metrics:
        for m in metrics["cvssMetricV30"]:
            if m.get("type") == "Secondary":
                cvss31_cna = m.get("cvssData", {}).get("baseScore", "")
    weaknesses = cve_data.get("weaknesses", [])
    if weaknesses:
        for w in weaknesses:
            for desc in w.get("description", []):
                if desc.get("lang") == "en":
                    cwe = desc.get("value", "")
                    cwe_source = w.get("source", "")
                    break
    return cvss31_nvd, cvss31_cna, cwe, cwe_source

def main():
    print(f"=== Сбор данных по {COMPONENT} ===")
    print(f"[*] API-ключ: {'✅ есть' if API_KEY else '❌ нет (лимит 5 запросов/30 сек)'}")

    all_vulns = []
    current = START_DATE
    while current < END_DATE:
        chunk_end = min(current + timedelta(days=119), END_DATE)
        vulns = fetch_nvd_interval(current, chunk_end)
        all_vulns.extend(vulns)
        print(f"    [+] Получено: {len(vulns)} записей.")
        current = chunk_end + timedelta(seconds=1)
        # Пауза: 6.5 сек без ключа, 1 сек с ключом
        pause = 1.0 if API_KEY else 6.5
        print(f"    [~] Пауза {pause} сек...")
        time.sleep(pause)

    print(f"\n[*] Всего найдено: {len(all_vulns)} записей.")
    if not all_vulns:
        print("Нет данных.")
        return

    headers = [
        "cve_id", "published_cve", "cwe", "cwe_source",
        "cvss31_nvd", "cvss31_cna", "epss", "epss_percentile",
        "description", "affected_versions", "fixed_version"
    ]
    rows = []
    for vuln in all_vulns:
        cve = vuln.get("cve", {})
        cve_id = cve.get("id")
        published = cve.get("published", "")[:10]
        cvss31_nvd, cvss31_cna, cwe, cwe_source = parse_cvss(cve)
        epss, epss_percentile = fetch_epss(cve_id)
        desc = next((d["value"] for d in cve.get("descriptions", []) if d.get("lang") == "en"), "")
        affected = fixed = ""
        for conf in cve.get("configurations", []):
            for node in conf.get("nodes", []):
                for cpe in node.get("cpeMatch", []):
                    if cpe.get("vulnerable"):
                        affected += cpe.get("criteria", "") + "; "
                        if cpe.get("versionEndExcluding"):
                            fixed = f"< {cpe['versionEndExcluding']}"
        rows.append([
            cve_id, published, cwe, cwe_source,
            cvss31_nvd, cvss31_cna, epss, epss_percentile,
            desc, affected, fixed
        ])
        print(f"    [+] Обработано: {cve_id}")
        time.sleep(0.1)

    with open(OUTPUT_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.writer(f)
        writer.writerow(headers)
        writer.writerows(rows)
    print(f"\n✅ Готово! Данные сохранены в {OUTPUT_CSV} ({len(rows)} строк).")

if __name__ == "__main__":
    main()
