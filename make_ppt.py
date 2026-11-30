from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.chart.data import CategoryChartData
from pptx.enum.chart import XL_CHART_TYPE
from pptx.enum.shapes import MSO_SHAPE

# --- ЦВЕТОВАЯ ПАЛИТРА (Cyberpunk / Tech) ---
BG_DARK = RGBColor(0x0A, 0x0F, 0x1A)       # Почти черный
ACCENT_BLUE = RGBColor(0x00, 0xD2, 0xFF)   # Неоновый голубой
ACCENT_RED = RGBColor(0xFF, 0x2A, 0x55)    # Неоновый красный
TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
TEXT_GRAY = RGBColor(0x8A, 0x95, 0xA5)
CARD_BG = RGBColor(0x15, 0x1F, 0x30)       # Фон для карточек

def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

def add_title(slide, text, top=0.5):
    title = slide.shapes.add_textbox(Inches(0.8), Inches(top), Inches(11), Inches(1))
    p = title.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(38)
    p.font.bold = True
    p.font.color.rgb = ACCENT_BLUE
    p.font.name = 'Segoe UI'
    return title

def add_card(slide, title, text, left, top, width, height, accent_color=ACCENT_BLUE):
    # Сама карточка
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid()
    shape.fill.fore_color.rgb = CARD_BG
    shape.line.color.rgb = accent_color
    shape.line.width = Pt(2)
    
    # Заголовок карточки
    tf = shape.text_frame
    tf.margin_left = Inches(0.2)
    tf.margin_top = Inches(0.2)
    
    p = tf.paragraphs[0]
    p.text = title
    p.font.size = Pt(20)
    p.font.bold = True
    p.font.color.rgb = accent_color
    
    # Текст карточки
    p2 = tf.add_paragraph()
    p2.text = text
    p2.font.size = Pt(16)
    p2.font.color.rgb = TEXT_WHITE
    p2.space_before = Pt(10)

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# --- СЛАЙД 1: Титульный ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
# Декоративные линии
line = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(1), Inches(3.5), Inches(0.1), Inches(2))
line.fill.solid(); line.fill.fore_color.rgb = ACCENT_RED; line.line.fill.background()

title_box = slide.shapes.add_textbox(Inches(1.5), Inches(3), Inches(10), Inches(2))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = "БЕЗОПАСНОСТЬ AI/ML"
p.font.size = Pt(24); p.font.color.rgb = ACCENT_BLUE; p.font.bold = True
p2 = tf.add_paragraph()
p2.text = "Анализ уязвимостей Streamlit"
p2.font.size = Pt(54); p2.font.color.rgb = TEXT_WHITE; p2.font.bold = True
p3 = tf.add_paragraph()
p3.text = "Автоматизированный пайплайн сбора CVE\nАвтор: Виктор Милехин"
p3.font.size = Pt(20); p3.font.color.rgb = TEXT_GRAY

# --- СЛАЙД 2: Проблема и решение (Карточки) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Проблема и Решение")
add_card(slide, "❌ Проблема", "Данные об уязвимостях разбросаны.\nCVSS не показывает реальный риск.\nРучной поиск занимает часы.", 0.8, 2, 3.5, 4, ACCENT_RED)
add_card(slide, "🎯 Цель", "Создать скрипт (ETL).\nСобрать CVE из NVD API.\nОбогатить данными EPSS и KEV.", 4.9, 2, 3.5, 4, ACCENT_BLUE)
add_card(slide, "✅ Результат", "Таблица (CSV) с 16 CVE.\nНайдены критичные RCE.\nГотовые рекомендации для CI/CD.", 9.0, 2, 3.5, 4, RGBColor(0x00, 0xFF, 0x88)) # Зеленый

# --- СЛАЙД 3: Архитектура (Схема + Псевдо-код) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Архитектура Пайплайна")

# Блоки схемы
shapes = [("NVD API", 1), ("Python\nScript", 3.5), ("CSV Data", 6)]
for text, left in shapes:
    s = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(2.5), Inches(1.8), Inches(1))
    s.fill.solid(); s.fill.fore_color.rgb = CARD_BG; s.line.color.rgb = ACCENT_BLUE
    s.text_frame.text = text; s.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE
    s.text_frame.paragraphs[0].font.bold = True; s.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER

# Стрелки
for left in [2.9, 5.4]:
    a = slide.shapes.add_shape(MSO_SHAPE.RIGHT_ARROW, Inches(left), Inches(2.8), Inches(0.5), Inches(0.4))
    a.fill.solid(); a.fill.fore_color.rgb = ACCENT_BLUE; a.line.fill.background()

# Псевдо-терминал
terminal = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(8), Inches(1.8), Inches(4.5), Inches(3.5))
terminal.fill.solid(); terminal.fill.fore_color.rgb = RGBColor(0x1E, 0x1E, 0x1E); terminal.line.color.rgb = TEXT_GRAY

tf = terminal.text_frame
tf.margin_left = Inches(0.2); tf.margin_top = Inches(0.2)
p = tf.paragraphs[0]
p.text = "> python collect_vulns.py"
p.font.name = 'Courier New'; p.font.color.rgb = RGBColor(0x00, 0xFF, 0x00); p.font.size = Pt(14)

p2 = tf.add_paragraph()
p2.text = "[*] Fetching NVD...\n[*] Enriching EPSS...\n[+] Found 16 CVEs.\n[+] Saved to CSV."
p2.font.name = 'Courier New'; p2.font.color.rgb = TEXT_WHITE; p2.font.size = Pt(14)

# --- СЛАЙД 4: Диаграмма (Donut Chart) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Распределение уязвимостей (CWE)")

chart_data = CategoryChartData()
chart_data.categories = ['RCE (Код)', 'Path Traversal', 'XSS', 'Другие']
chart_data.add_series('CVE', (9, 3, 1, 3)) # 16 всего

chart = slide.shapes.add_chart(XL_CHART_TYPE.DOUGHNUT, Inches(1), Inches(2), Inches(11), Inches(5), chart_data).chart
chart.has_legend = True
chart.legend.font.color.rgb = TEXT_WHITE
chart.legend.font.size = Pt(18)

colors = [ACCENT_RED, ACCENT_BLUE, RGBColor(0xFF, 0xD7, 0x00), TEXT_GRAY]
for i, point in enumerate(chart.plots[0].series[0].points):
    point.format.fill.solid()
    point.format.fill.fore_color.rgb = colors[i]

# --- СЛАЙД 5: Таблица данных ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Ключевые уязвимости (из 16)")

rows, cols = 5, 4
table = slide.shapes.add_table(rows, cols, Inches(1), Inches(2), Inches(11), Inches(3.5)).table

headers = ["CVE ID", "Тип (CWE)", "CVSS", "EPSS"]
for i, h in enumerate(headers):
    cell = table.cell(0, i)
    cell.text = h
    cell.fill.solid(); cell.fill.fore_color.rgb = ACCENT_BLUE
    cell.text_frame.paragraphs[0].font.color.rgb = BG_DARK
    cell.text_frame.paragraphs[0].font.bold = True

data = [
    ["CVE-2024-41112", "RCE (CWE-94)", "9.8", "0.013"],
    ["CVE-2024-41113", "RCE (CWE-94)", "9.8", "0.013"],
    ["CVE-2022-35918", "Path Traversal", "6.5", "0.017"],
    ["CVE-2023-27494", "XSS (CWE-79)", "6.1", "0.004"]
]

for r, row in enumerate(data, 1):
    for c, val in enumerate(row):
        cell = table.cell(r, c)
        cell.text = val
        cell.fill.solid(); cell.fill.fore_color.rgb = CARD_BG
        cell.text_frame.paragraphs[0].font.color.rgb = TEXT_WHITE

# --- СЛАЙД 6: Кейс уязвимости ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Глубокий разбор: Path Traversal")

add_card(slide, "Уязвимость", "CVE-2022-35918\n\nПозволяла читать файлы на сервере (например, /etc/passwd) через манипуляции с URL.", 1, 2, 5, 3, ACCENT_RED)
add_card(slide, "Исправление", "В версии 1.11.1 добавлена строгая валидация путей.\n\nРезультат: выход за пределы директории заблокирован.", 7, 2, 5, 3, RGBColor(0x00, 0xFF, 0x88))

# --- СЛАЙД 7: Рекомендации ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Рекомендации для DevSecOps")

recs = [
    "Обновить Streamlit до версии >= 1.11.1",
    "Внедрить pip-audit в CI/CD пайплайн",
    "Запускать приложение под непривилегированным пользователем",
    "Использовать Nginx как reverse-proxy с HTTPS",
    "Регулярно парсить NVD и GitHub Advisory"
]

for i, rec in enumerate(recs):
    # Иконка галочки
    icon = slide.shapes.add_shape(MSO_SHAPE.OVAL, Inches(1), Inches(2 + i*0.8), Inches(0.4), Inches(0.4))
    icon.fill.solid(); icon.fill.fore_color.rgb = ACCENT_BLUE; icon.line.fill.background()
    icon.text_frame.text = "✓"; icon.text_frame.paragraphs[0].font.color.rgb = BG_DARK
    icon.text_frame.paragraphs[0].font.bold = True; icon.text_frame.paragraphs[0].alignment = PP_ALIGN.CENTER
    
    # Текст
    tb = slide.shapes.add_textbox(Inches(1.8), Inches(2.05 + i*0.8), Inches(10), Inches(0.5))
    p = tb.text_frame.paragraphs[0]
    p.text = rec
    p.font.size = Pt(22); p.font.color.rgb = TEXT_WHITE

# --- СЛАЙД 8: Выводы ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Заключение")
add_card(slide, "Главный вывод", "Streamlit — безопасный инструмент, но требует контроля зависимостей. Уязвимости типа RCE составляют 56% (9 из 16), что требует немедленного обновления.", 1, 2.5, 11, 2.5, ACCENT_BLUE)

# --- СЛАЙД 9: Финал ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
title_box = slide.shapes.add_textbox(Inches(1), Inches(3), Inches(11), Inches(2))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = "СПАСИБО ЗА ВНИМАНИЕ"
p.font.size = Pt(60); p.font.bold = True; p.font.color.rgb = TEXT_WHITE; p.alignment = PP_ALIGN.CENTER

p2 = tf.add_paragraph()
p2.text = "github.com/vmilekhin/streamlit-vulns"
p2.font.size = Pt(24); p2.font.color.rgb = ACCENT_BLUE; p2.alignment = PP_ALIGN.CENTER

prs.save('streamlit_vulns_presentation.pptx')
print("✅ Вау-презентация готова! Сохранено в streamlit_vulns_presentation.pptx")
