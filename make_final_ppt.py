from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Палитра
BG_DARK = RGBColor(0x0A, 0x0F, 0x1A)
ACCENT_BLUE = RGBColor(0x00, 0xD2, 0xFF)
ACCENT_RED = RGBColor(0xFF, 0x2A, 0x55)
TEXT_WHITE = RGBColor(0xFF, 0xFF, 0xFF)
CARD_BG = RGBColor(0x15, 0x1F, 0x30)

def set_bg(slide):
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = BG_DARK

def add_title(slide, text, top=0.5):
    title = slide.shapes.add_textbox(Inches(0.8), Inches(top), Inches(11.5), Inches(1))
    p = title.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(32)
    p.font.bold = True
    p.font.color.rgb = ACCENT_BLUE
    p.font.name = 'Segoe UI'

prs = Presentation()
prs.slide_width = Inches(13.333)
prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# --- СЛАЙД 1: Титульный ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
title_box = slide.shapes.add_textbox(Inches(1), Inches(2.5), Inches(11), Inches(2))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = "Уязвимости компонентов ИИ: Streamlit"
p.font.size = Pt(44); p.font.color.rgb = TEXT_WHITE; p.font.bold = True
p2 = tf.add_paragraph()
p2.text = "Анализ баз NVD, OSV, БДУ ФСТЭК и EPSS\nАвтор: Виктор Милехин"
p2.font.size = Pt(24); p2.font.color.rgb = ACCENT_BLUE
p3 = tf.add_paragraph()
p3.text = f"Собрано 16 CVE за период 2020–2026 гг."
p3.font.size = Pt(20); p3.font.color.rgb = TEXT_WHITE

# --- СЛАЙД 2: Пересечение баз (Вопрос 1) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Совпадение данных в базах")
# Добавляем график 1
slide.shapes.add_picture("chart_q1_overlap.png", Inches(0.5), Inches(1.8), height=Inches(4.5))
# Текст
text_box = slide.shapes.add_textbox(Inches(8), Inches(2), Inches(5), Inches(4))
tf = text_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Главный вывод:"
p.font.size = Pt(22); p.font.bold = True; p.font.color.rgb = ACCENT_BLUE
p2 = tf.add_paragraph()
p2.text = "• NVD и OSV/GHSA пересекаются, но OSV предоставляет больше данных для разработчика (коммиты, точные версии).\n\n• В БДУ ФСТЭК записи о Streamlit отсутствуют (это нормально для зарубежного Open-Source, оставляем поля пустыми)."
p2.font.size = Pt(16); p2.font.color.rgb = TEXT_WHITE

# --- СЛАЙД 3: Типы уязвимостей и Риски (Вопросы 2-3) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Типы уязвимостей и реальный риск")
# Добавляем графики 2 и 3
slide.shapes.add_picture("chart_q2_cwe.png", Inches(0.2), Inches(1.5), height=Inches(4.5))
slide.shapes.add_picture("chart_q3_cvss_epss.png", Inches(6.5), Inches(1.5), height=Inches(4.5))
# Текст внизу
text_box = slide.shapes.add_textbox(Inches(0.5), Inches(6.2), Inches(12), Inches(1))
tf = text_box.text_frame
p = tf.paragraphs[0]
p.text = "Вывод: Большинство уязвимостей — RCE (выполнение кода). Все они имеют низкий EPSS (не эксплуатируются массово) и отсутствуют в KEV."
p.font.size = Pt(18); p.font.color.rgb = TEXT_WHITE

# --- СЛАЙД 4: Разбор уязвимости (Вопрос 4 / Шаг 4) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Разбор CVE-2022-35918 (Path Traversal)")
# Блок Код ДО
card1 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(0.5), Inches(2), Inches(6), Inches(4))
card1.fill.solid(); card1.fill.fore_color.rgb = CARD_BG; card1.line.color.rgb = ACCENT_RED
tf1 = card1.text_frame
p = tf1.paragraphs[0]
p.text = "Код ДО (Уязвим):"
p.font.color.rgb = ACCENT_RED; p.font.bold = True; p.font.size = Pt(20)
p2 = tf1.add_paragraph()
p2.text = "# Открываем файл по пути из URL\nuser_path = request.args.get('file')\nwith open(user_path, 'r') as f:\n    return f.read()\n\n# Атака: ?file=../../etc/passwd"
p2.font.name = 'Courier New'; p2.font.color.rgb = TEXT_WHITE; p2.font.size = Pt(16)

# Блок Код ПОСЛЕ
card2 = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(6.8), Inches(2), Inches(6), Inches(4))
card2.fill.solid(); card2.fill.fore_color.rgb = CARD_BG; card2.line.color.rgb = RGBColor(0x00, 0xFF, 0x88)
tf2 = card2.text_frame
p = tf2.paragraphs[0]
p.text = "Код ПОСЛЕ (Исправлено):"
p.font.color.rgb = RGBColor(0x00, 0xFF, 0x88); p.font.bold = True; p.font.size = Pt(20)
p2 = tf2.add_paragraph()
p2.text = "import os\nbase_dir = os.path.abspath('safe_dir')\nuser_path = os.path.abspath(os.path.join(base_dir, file))\n\nif not user_path.startswith(base_dir):\n    raise Exception('Path Traversal!')"
p2.font.name = 'Courier New'; p2.font.color.rgb = TEXT_WHITE; p2.font.size = Pt(16)

# --- СЛАЙД 5: Модель угроз и Рекомендации (Шаг 5 и 8) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Модель угроз и рекомендации")

text_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(5.5), Inches(5))
tf = text_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Сценарий атаки (ФСТЭК):"
p.font.size = Pt(22); p.font.bold = True; p.font.color.rgb = ACCENT_RED
p2 = tf.add_paragraph()
p2.text = "• Нарушитель: Уровень Н2 (внешний).\n• Техника ATT&CK: T1006 (File and Directory Discovery).\n• УБИ.037: Угроза несанкционированного доступа к файлам.\n\nДействие: злоумышленник сканирует порты, находит Streamlit, читает конфиги через Path Traversal."
p2.font.size = Pt(16); p2.font.color.rgb = TEXT_WHITE

# Рекомендации (3 штуки)
rec_box = slide.shapes.add_textbox(Inches(7), Inches(1.8), Inches(5.5), Inches(5))
tf = rec_box.text_frame
tf.word_wrap = True
p = tf.paragraphs[0]
p.text = "Рекомендации разработчику:"
p.font.size = Pt(22); p.font.bold = True; p.font.color.rgb = RGBColor(0x00, 0xFF, 0x88)
p2 = tf.add_paragraph()
p2.text = "1. Обновить Streamlit до версии >= 1.11.1.\n\n2. Внедрить автоматический аудит (pip-audit) в CI/CD пайплайн.\n\n3. Изолировать приложение: запускать от непривилегированного пользователя и использовать Nginx с HTTPS."
p2.font.size = Pt(18); p2.font.color.rgb = TEXT_WHITE; p2.space_before = Pt(10)

prs.save('streamlit_vulns_FINAL.pptx')
print("✅ Финальная презентация (5 слайдов) сохранена в streamlit_vulns_FINAL.pptx")
