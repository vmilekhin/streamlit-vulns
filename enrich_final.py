import pandas as pd
import requests
import time
from datetime import datetime

# Загружаем наш текущий CSV
df = pd.read_csv("streamlit_vulnerabilities.csv")
cves = df['cve_id'].tolist()

print(f"[*] Начинаем обработку {len(cves)} записей...")

# 1. Получаем данные KEV (CISA)
print("[*] Скачиваем CISA KEV...")
kev_data = requests.get("https://www.cisa.gov/sites/default/files/feeds/known_exploited_vulnerabilities.json").json()
kev_dict = {v['cveID']: v['dateAdded'] for v in kev_data['vulnerabilities']}

# 2. Обогащение OSV
print("[*] Обогащаем данными OSV...")
osv_enrichment = {}
try:
    osv_res = requests.post("https://api.osv.dev/v1/query", json={"package": {"name": "streamlit", "ecosystem": "PyPI"}}).json()
    for vuln in osv_res.get("vulns", []):
        for alias in vuln.get("aliases", []):
            if alias.startswith("CVE-"):
                ghsa = vuln.get("id") if vuln.get("id").startswith("GHSA") else ""
                fix_ver = ""
                fix_commit = ""
                for affected in vuln.get("affected", []):
                    for rng in affected.get("ranges", []):
                        for ev in rng.get("events", []):
                            if "fixed" in ev: fix_ver = ev["fixed"]
                for ref in vuln.get("references", []):
                    if "commit" in ref.get("url", ""):
                        fix_commit = ref.get("url")
                osv_enrichment[alias] = {"ghsa_id": ghsa, "fixed_version": fix_ver, "fix_commit": fix_commit}
except Exception as e:
    print(f"Ошибка OSV: {e}")

# 3. Формируем итоговую таблицу
final_rows = []
for _, row in df.iterrows():
    cve = row['cve_id']
    osv_info = osv_enrichment.get(cve, {})
    
    # Подготовка полей
    in_kev = "TRUE" if cve in kev_dict else "FALSE"
    kev_date = kev_dict.get(cve, "")
    
    # Заполняем таблицу (поля БДУ и reporter/channel придется добавить вручную позже)
    new_row = {
        "cve_id": cve,
        "ghsa_id": osv_info.get("ghsa_id", ""),
        "osv_id": osv_info.get("ghsa_id", ""), # Упрощаем, OSV ID совпадает с GHSA
        "bdu_id": "",           # Заполнить вручную, если есть
        "published_cve": row['published_cve'],
        "published_bdu": "",    # Заполнить вручную
        "cwe": row['cwe'],
        "cwe_source": row['cwe_source'],
        "cvss31_nvd": row['cvss31_nvd'],
        "cvss31_cna": row['cvss31_cna'],
        "cvss40": "",
        "cvss_bdu": "",         # Заполнить вручную
        "cvss_bdu_version": "", # Заполнить вручную
        "epss": row['epss'],
        "epss_percentile": row['epss_percentile'],
        "epss_date": datetime.now().strftime("%Y-%m-%d"),
        "in_kev": in_kev,
        "kev_date_added": kev_date,
        "affected": row['affected_versions'],
        "fixed_version": osv_info.get("fixed_version", row['fixed_version']),
        "fix_commit": osv_info.get("fix_commit", ""),
        "fix_date": "",
        "reporter": "",
        "channel": "",
        "snapshot_date": datetime.now().strftime("%Y-%m-%d")
    }
    final_rows.append(new_row)
    print(f"    [+] Обработано: {cve}")

# Сохраняем
final_df = pd.DataFrame(final_rows)
final_df.to_csv("final_vulnerabilities.csv", index=False)
print("\n✅ Финальная таблица сохранена в final_vulnerabilities.csv")
