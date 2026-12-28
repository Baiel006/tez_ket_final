# check_links.py
import os
import re


def check_templates_for_bad_links():
    templates_dir = 'templates'
    bad_patterns = [
        r'href=["\']/search/["\']',
        r'href=["\']/create/["\']',
        r'href=["\']search/["\']',
        r'href=["\']create/["\']',
        r'href=["\']my-trips/["\']',
    ]

    for root, dirs, files in os.walk(templates_dir):
        for file in files:
            if file.endswith('.html'):
                filepath = os.path.join(root, file)
                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                for pattern in bad_patterns:
                    matches = re.findall(pattern, content)
                    if matches:
                        print(f"⚠️  Найдены проблемные ссылки в {filepath}:")
                        for match in matches:
                            print(f"   - {match}")

    print("\n✅ Проверка завершена")


if __name__ == '__main__':
    check_templates_for_bad_links()