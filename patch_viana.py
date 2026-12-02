import os
import re
from PIL import Image

print("Starting VianaDesk exact customization patch...")

# 1. تغییر نام برنامه به VianaDesk و تنظیم کپی‌رایت
def replace_in_file(filepath, replacements):
    if not os.path.exists(filepath):
        return
    with open(filepath, 'r', encoding='utf-8', errors='ignore') as f:
        content = f.read()
    new_content = content
    for old, new in replacements:
        new_content = re.sub(old, new, new_content)
    if new_content != content:
        with open(filepath, 'w', encoding='utf-8') as f:
            f.write(new_content)
        print(f"Patched: {filepath}")

# تغییر نام در فایل‌های پیکربندی و CMake/Cargo/Dart
text_replacements = [
    (r'VianaRemote', 'VianaDesk'),
    (r'RustDesk', 'VianaDesk'),
    (r'Copyright © 2026 Purslane Tech Pte\. Ltd\.', 'Copyright © 2026 Viana Digital'),
    (r'Purslane Tech Pte\. Ltd\.', 'Viana Digital'),
    (r'IT Support Info', 'IT Support'),
]

for root, dirs, files in os.walk('.'):
    if '.git' in dirs:
        dirs.remove('.git')
    for file in files:
        if file.endswith(('.dart', '.rs', '.toml', '.txt', '.rc', '.json', '.xml', '.html')):
            replace_in_file(os.path.join(root, file), text_replacements)

# 2. اصلاح صفحه About: حذف Privacy Statement و تغییر لینک Website به vianadigital.com
about_files = [
    'flutter/lib/desktop/pages/desktop_setting_page.dart',
    'flutter/lib/common/widgets/dialog.dart',
]
for root, dirs, files in os.walk('flutter/lib'):
    for file in files:
        if file.endswith('.dart'):
            p = os.path.join(root, file)
            with open(p, 'r', encoding='utf-8') as f:
                c = f.read()
            orig = c
            # تغییر لینک وب‌سایت به vianadigital.com
            c = c.replace('https://rustdesk.com', 'https://vianadigital.com')
            c = c.replace('http://rustdesk.com', 'https://vianadigital.com')
            # حذف بخش Privacy Statement
            c = re.sub(r'.*Privacy Statement.*\n?', '', c)
            c = re.sub(r'.*privacy.*\n?', lambda m: '' if 'launchUrl' in m.group(0) or 'Text(' in m.group(0) else m.group(0), c, flags=re.IGNORECASE)
            if c != orig:
                with open(p, 'w', encoding='utf-8') as f:
                    f.write(c)
                print(f"Updated About/Links in: {p}")

# 4. اعمال رنگ‌های سازمانی Viana Blue (0xFF0078D4) و Viana Yellow (0xFFF6B100) در Light و Dark Mode
theme_file = 'flutter/lib/common.dart'
if os.path.exists(theme_file):
    with open(theme_file, 'r', encoding='utf-8') as f:
        t_content = f.read()
    # جایگزینی رنگ‌های اصلی تم
    t_content = re.sub(r'Color\(0xFF024D94\)', 'Color(0xFF0078D4)', t_content, flags=re.IGNORECASE)
    t_content = re.sub(r'Color\(0xFF2C8CFF\)', 'Color(0xFF0078D4)', t_content, flags=re.IGNORECASE)
    t_content = re.sub(r'Colors\.blue(\[[^\]]+\])?', 'const Color(0xFF0078D4)', t_content)
    t_content = re.sub(r'Colors\.amber(\[[^\]]+\])?', 'const Color(0xFFF6B100)', t_content)
    with open(theme_file, 'w', encoding='utf-8') as f:
        f.write(t_content)
    print("Applied Viana Blue (#0078d4) & Viana Yellow (#f6b100) theme.")

# تزریق ThemeOverride برای تضمین رنگ در هر دو حالت لایت و دارک مود
main_dart = 'flutter/lib/main.dart'
if os.path.exists(main_dart):
    with open(main_dart, 'r', encoding='utf-8') as f:
        m_content = f.read()
    m_content = m_content.replace('primarySwatch: Colors.blue', 'primaryColor: const Color(0xFF0078D4)')
    with open(main_dart, 'w', encoding='utf-8') as f:
        f.write(m_content)

# 6. تبدیل و جایگزینی آیکون و لوگو (حذف پس‌زمینه سفید و تولید ICO/PNG)
def make_transparent(img_path, out_path, size=None):
    img = Image.open(img_path).convert("RGBA")
    datas = img.getdata()
    newData = []
    for item in datas:
        # حذف پیکسل‌های سفید و نزدیک به سفید
        if item[0] > 235 and item[1] > 235 and item[2] > 235:
            newData.append((255, 255, 255, 0))
        else:
            newData.append(item)
    img.putdata(newData)
    # برش حاشیه‌های خالی اطراف لوگو
    bbox = img.getbbox()
    if bbox:
        img = img.crop(bbox)
    if size:
        img = img.resize(size, Image.Resampling.LANCZOS)
    img.save(out_path, "PNG")

if os.path.exists('viana_assets/icon_mark.jpg'):
    # ساخت آیکون برنامه و Tray
    make_transparent('viana_assets/icon_mark.jpg', 'res/icon.png', (256, 256))
    make_transparent('viana_assets/icon_mark.jpg', 'flutter/assets/icon.png', (256, 256))
    make_transparent('viana_assets/icon_mark.jpg', 'res/tray-icon.png', (64, 64))
    # ساخت فایل ICO ویندوز
    icon_img = Image.open('res/icon.png')
    icon_img.save('res/icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    if os.path.exists('flutter/windows/runner/resources/app_icon.ico'):
        icon_img.save('flutter/windows/runner/resources/app_icon.ico', format='ICO', sizes=[(256, 256), (128, 128), (64, 64), (48, 48), (32, 32), (16, 16)])
    print("Replaced app icons (.ico & .png) with Viana mark.")

if os.path.exists('viana_assets/logo_full.jpg'):
    # جایگزینی لوگوی کامل در هدر بالای برنامه
    make_transparent('viana_assets/logo_full.jpg', 'flutter/assets/logo.png')
    print("Replaced full header logo with Viana Digital Transformation logo.")

print("All VianaDesk patches completed successfully!")
