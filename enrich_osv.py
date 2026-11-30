import csv
import requests
import time

INPUT_CSV = "streamlit_vulnerabilities.csv"
OUTPUT_CSV = "streamlit_vulnerabilities_enriched.csv"

def fetch_osv_data(cve_id):
    """Ищет уязвимость в OSV по алиасу (CVE)"""
    url = "https://api.osv.dev/v1/query"
    payload = {"package": {"name": "streamlit", "ecosystem": "PyPI"}}
    
    try:
        # OSV API позволяет искать по всему пакету
        res = requests.post(url, json=payload, timeout=15).json()
        vulns = res.get("vulns", [])
        
        for v in vulns:
            aliases = v.get("aliases", [])
            if cve_id in aliases or v.get("id") == cve_id:
                ghsa_id = v.get("id") if v.get("id").startswith("GHSA") else ""
                fixed_version = ""
                fix_commit = ""
                
                # Ищем исправленные версии
                for affected in v.get("affected", []):
                    for rng in affected.get("ranges", []):
                        for event in rng.get("events", []):
                            if "fixed" in event:
                                fixed_version = event["fixed"]
                    # Ищем коммиты
                    for db_specific in affected.get("database_specific", {}).get("specific", []):
                        pass # Тут сложная структура, часто просто нет ссылки на коммит в OSV
                
                # Ищем коммиты в ссылках
                for ref in v.get("references", []):
                    if "commit" in ref.get("url", "") or "github.com/streamlit/streamlit/commit" in ref.get("url", ""):
                        fix_commit = ref["url"]
                
                return ghsa_id, fixed_version, fix_commit
    except Exception as e:
        print(f"Ошибка OSV для {cve_id}: {e}")
    
    return "", "", ""

def main():
    print("Обогащение данных из OSV...")
    rows = []
    with open(INPUT_CSV, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        fieldnames = reader.fieldnames + ["ghsa_id", "osv_fixed_version", "osv_fix_commit"]
        
        for row in reader:
            cve_id = row["cve_id"]
            print(f"Ищем {cve_id}...")
            ghsa, fixed, commit = fetch_osv_data(cve_id)
            
            row["ghsa_id"] = ghsa
            row["osv_fixed_version"] = fixed
            row["osv_fix_commit"] = commit
            rows.append(row)
            time.sleep(0.5)

    with open(OUTPUT_CSV, 'w', encoding='utf-8', newline='') as f:
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        writer.writerows(rows)
    
    print(f"✅ Готово! Сохранено в {OUTPUT_CSV}")

if __name__ == "__main__":
    main()
