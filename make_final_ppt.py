from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN
from pptx.enum.shapes import MSO_SHAPE

# Палитра ВШЭ
BG_COLOR = RGBColor(0xF4, 0xF7, 0xFA)
TEXT_MAIN = RGBColor(0x1A, 0x1A, 0x1A)
TEXT_BLUE = RGBColor(0x00, 0x25, 0x6B)
ACCENT_RED = RGBColor(0xC8, 0x10, 0x2E)
CARD_BG = RGBColor(0xFF, 0xFF, 0xFF)
BORDER_GRAY = RGBColor(0xCC, 0xD1, 0xD9)

def set_bg(slide):
    slide.background.fill.solid()
    slide.background.fill.fore_color.rgb = BG_COLOR

def add_title(slide, text, top=0.4):
    shape = slide.shapes.add_shape(MSO_SHAPE.RECTANGLE, Inches(0.5), Inches(top+0.1), Inches(0.1), Inches(0.6))
    shape.fill.solid(); shape.fill.fore_color.rgb = TEXT_BLUE; shape.line.fill.background()
    title = slide.shapes.add_textbox(Inches(0.8), Inches(top), Inches(11.5), Inches(0.8))
    p = title.text_frame.paragraphs[0]
    p.text = text
    p.font.size = Pt(28); p.font.bold = True; p.font.color.rgb = TEXT_BLUE; p.font.name = 'Arial'

def add_card(slide, title, text, left, top, width, height, is_danger=False):
    shape = slide.shapes.add_shape(MSO_SHAPE.ROUNDED_RECTANGLE, Inches(left), Inches(top), Inches(width), Inches(height))
    shape.fill.solid(); shape.fill.fore_color.rgb = CARD_BG
    shape.line.color.rgb = BORDER_GRAY; shape.line.width = Pt(1.5)
    tf = shape.text_frame; tf.margin_left = Inches(0.2); tf.margin_top = Inches(0.2)
    p = tf.paragraphs[0]; p.text = title; p.font.size = Pt(18); p.font.bold = True
    p.font.color.rgb = ACCENT_RED if is_danger else TEXT_BLUE
    p2 = tf.add_paragraph(); p2.text = text; p2.font.size = Pt(14); p2.font.color.rgb = TEXT_MAIN; p2.space_before = Pt(10)

prs = Presentation()
prs.slide_width = Inches(13.333); prs.slide_height = Inches(7.5)
blank_layout = prs.slide_layouts[6]

# --- СЛАЙД 1: Титульный (Компонент и цифры) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
title_box = slide.shapes.add_textbox(Inches(1), Inches(2), Inches(11), Inches(3.5))
tf = title_box.text_frame
p = tf.paragraphs[0]
p.text = "Уязвимости компонента Streamlit в AI/ML-сервисах"
p.font.size = Pt(38); p.font.color.rgb = TEXT_BLUE; p.font.bold = True
p2 = tf.add_paragraph()
p2.text = "\nСтудент группы МИБСИ261\nМилехин Виктор Викторович"
p2.font.size = Pt(20); p2.font.color.rgb = TEXT_MAIN
p3 = tf.add_paragraph()
p3.text = "\nВариант 17: Streamlit (веб-фреймворк для ML-демо)"
p3.font.size = Pt(18); p3.font.color.rgb = TEXT_BLUE; p3.font.bold = True
p4 = tf.add_paragraph()
p4.text = "Найдено: 16 CVE. Совпадений во всех трех базах (NVD, OSV, БДУ): 0."
p4.font.size = Pt(18); p4.font.color.rgb = ACCENT_RED; p4.font.bold = True

# --- СЛАЙД 2: График (Вывод по вопросам 1-3) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Сравнение данных (Вопросы 1-3)")
# Вставляем один самый показательный график (например, пересечение баз или CWE)
slide.shapes.add_picture("chart_q2_cwe.png", Inches(0.5), Inches(1.8), height=Inches(4.5))
add_card(slide, "Главный вывод", "• База OSV/GitHub дает больше данных, чем NVD.\n• В БДУ ФСТЭК записей нет (норма для зарубежного Open-Source).\n• Большинство уязвимостей — RCE (выполнение кода), но EPSS низкий, в KEV их нет.", 7.5, 2, 5, 4, False)

# --- СЛАЙД 3: Уязвимость и Код (до/после) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Разбор CVE-2022-35918 (Path Traversal)")
add_card(slide, "Код ДО (Уязвим):", "user_path = request.args.get('file')\nwith open(user_path, 'r') as f:\n    return f.read()\n\n# Атака: ?file=../../etc/passwd", 0.5, 2, 6, 3.5, True)
add_card(slide, "Код ПОСЛЕ (Исправлено):", "import os\nbase_dir = os.path.abspath('safe_dir')\nuser_path = os.path.abspath(os.path.join(base_dir, file))\n\nif not user_path.startswith(base_dir):\n    raise Exception('Path Traversal!')", 6.8, 2, 6, 3.5, False)

# --- СЛАЙД 4: Модель угроз (ФСТЭК) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Модель угроз (Сценарий атаки)")
add_card(slide, "Нарушитель и Угрозы", "Уровень нарушителя: Н2 (внешний).\nТактика: Initial Access.\nТехника ATT&CK: T1006 (File Discovery).\nУгроза ФСТЭК: УБИ.037 (Несанкционированный доступ к файлам).\n\nСценарий: сканирование портов -> поиск Streamlit -> чтение конфигов через Path Traversal.", 1, 2.5, 11, 3.5, True)

# --- СЛАЙД 5: Рекомендации (3 штуки) ---
slide = prs.slides.add_slide(blank_layout)
set_bg(slide)
add_title(slide, "Рекомендации разработчику")
add_card(slide, "1. Обновление", "Обновить Streamlit до версии >= 1.11.1 (и далее до актуальной).", 0.5, 2, 4, 2.5, False)
add_card(slide, "2. Автоматизация", "Внедрить pip-audit в CI/CD пайплайн для автоматического поиска уязвимостей.", 4.7, 2, 4, 2.5, False)
add_card(slide, "3. Изоляция", "Запускать от непривилегированного пользователя + использовать Nginx с HTTPS.", 8.9, 2, 4, 2.5, False)

prs.save('streamlit_vulns_SHAG8.pptx')
print("✅ Презентация строго по Шагу 8 (5 слайдов) сохранена в streamlit_vulns_SHAG8.pptx")
