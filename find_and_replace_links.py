# find_and_replace_links.py
import os
import re


def find_and_replace_links():
    templates_dir = 'templates'

    # Паттерны для поиска и их замены
    replacements = {
        r'href=["\']/search/["\']': 'href="{% url \'search_trips\' %}"',
        r'href=["\']/create/["\']': 'href="{% url \'create_trip\' %}"',
        r'href=["\']search/["\']': 'href="{% url \'search_trips\' %}"',
        r'href=["\']create/["\']': 'href="{% url \'create_trip\' %}"',
        r'href=["\']my-trips/["\']': 'href="{% url \'my_trips\' %}"',
    }

    for root, dirs, files in os.walk(templates_dir):
        for file in files:
            if file.endswith('.html'):
                filepath = os.path.join(root, file)
                print(f"\n🔍 Проверка файла: {filepath}")

                with open(filepath, 'r', encoding='utf-8') as f:
                    content = f.read()

                changed = False
                for pattern, replacement in replacements.items():
                    matches = re.findall(pattern, content)
                    if matches:
                        print(f"   Найдены ссылки: {matches}")
                        content = re.sub(pattern, replacement, content)
                        changed = True

                if changed:
                    # Создаем backup
                    backup_path = filepath + '.bak'
                    with open(backup_path, 'w', encoding='utf-8') as f:
                        f.write(content)
                    print(f"   ✅ Файл обновлен, backup: {backup_path}")

                    # Записываем исправленный файл
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(content)
                else:
                    print("   ✅ Нет проблемных ссылок")

    print("\n🎉 Все файлы проверены и обновлены!")


if __name__ == '__main__':
    find_and_replace_links()