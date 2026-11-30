import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

# Настройка стиля
plt.style.use('ggplot')
sns.set_theme(style="whitegrid")
plt.rcParams['font.family'] = 'DejaVu Sans'

# Загружаем данные
df = pd.read_csv("final_vulnerabilities.csv")

# --- Вопрос 1: Пересечение баз ---
# Упрощенно считаем: если ghsa_id не пустой и bdu_id не пустой
has_ghsa = df['ghsa_id'].notna() & (df['ghsa_id'] != '')
has_bdu = df['bdu_id'].notna() & (df['bdu_id'] != '')

both = (has_ghsa & has_bdu).sum()
only_ghsa = (has_ghsa & ~has_bdu).sum()
only_bdu = (~has_ghsa & has_bdu).sum()
neither = (~has_ghsa & ~has_bdu).sum()

plt.figure(figsize=(8, 5))
plt.bar(['В обеих базах', 'Только OSV/GHSA', 'Только БДУ', 'Ни в одной'], [both, only_ghsa, only_bdu, neither], color=['#2ecc71', '#3498db', '#e74c3c', '#95a5a6'])
plt.title('Совпадение данных в базах (Вопрос 1)')
plt.ylabel('Количество уязвимостей')
plt.savefig('chart_q1_overlap.png')
plt.close()

# --- Вопрос 2: Топ CWE ---
plt.figure(figsize=(10, 6))
cwe_counts = df['cwe'].value_counts().head(5)
sns.barplot(x=cwe_counts.values, y=cwe_counts.index, palette='viridis')
plt.title('Топ-5 классов уязвимостей (CWE) в Streamlit')
plt.xlabel('Количество')
plt.ylabel('Тип ошибки (CWE)')
plt.savefig('chart_q2_cwe.png')
plt.close()

# --- Вопрос 3: CVSS vs EPSS ---
plt.figure(figsize=(8, 6))
# Преобразуем CVSS в числа (убираем вектор в скобках)
df['cvss_num'] = df['cvss31_nvd'].astype(str).str.extract(r'(\d+\.\d+)')[0].astype(float)
df['epss_num'] = pd.to_numeric(df['epss'], errors='coerce')

# Отмечаем KEV другим цветом
colors = ['red' if x == 'TRUE' else 'blue' for x in df['in_kev']]
plt.scatter(df['cvss_num'], df['epss_num'], c=colors, alpha=0.7, s=100)
plt.title('Сравнение CVSS и EPSS (Красные — в KEV)')
plt.xlabel('Оценка CVSS')
plt.ylabel('Вероятность EPSS')
plt.grid(True)
plt.savefig('chart_q3_cvss_epss.png')
plt.close()

print("✅ Графики сохранены: chart_q1_overlap.png, chart_q2_cwe.png, chart_q3_cvss_epss.png")
