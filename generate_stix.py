from stix2 import Vulnerability, Software, AttackPattern, Relationship, Bundle
from datetime import datetime

# 1. Уязвимое ПО (Software)
streamlit_app = Software(
    name="Streamlit",
    version="< 1.11.1",
    cpe="cpe:2.3:a:snowflake:streamlit:*:*:*:*:*:*:*:*"
)

# 2. Уязвимость (Vulnerability)
cve_2022_35918 = Vulnerability(
    name="CVE-2022-35918",
    description="Directory traversal in Streamlit allows attackers to read files on the web server.",
    external_references=[
        {"source_name": "cve", "external_id": "CVE-2022-35918", "url": "https://nvd.nist.gov/vuln/detail/CVE-2022-35918"}
    ]
)

# 3. Шаблон атаки (Attack Pattern - CAPEC)
capec_126 = AttackPattern(
    name="Path Traversal",
    description="An adversary uses relative paths (../) to access files outside the restricted directory.",
    external_references=[
        {"source_name": "capec", "external_id": "CAPEC-126", "url": "https://capec.mitre.org/data/definitions/126.html"}
    ]
)

# 4. Связи (Relationships)
rel_targets = Relationship(
    relationship_type="targets",
    source_ref=capec_126.id,
    target_ref=streamlit_app.id
)

rel_exploits = Relationship(
    relationship_type="exploits",
    source_ref=capec_126.id,
    target_ref=cve_2022_35918.id
)

# 5. Собираем в Bundle (файл STIX)
bundle = Bundle(objects=[streamlit_app, cve_2022_35918, capec_126, rel_targets, rel_exploits])

# Сохраняем
with open("cve-2022-35918-stix.json", "w") as f:
    f.write(bundle.serialize(pretty=True))

print("✅ STIX файл сохранен как cve-2022-35918-stix.json")
