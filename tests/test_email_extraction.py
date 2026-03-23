import sys
import os
import unittest
from types import ModuleType

# Загружаем модуль email_extraction (файл без расширения .py)
parent_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
email_extraction_path = os.path.join(parent_dir, 'email_extraction')

# Создаём модуль и выполняем файл в его пространстве имён
email_extraction = ModuleType('email_extraction')
with open(email_extraction_path, 'r', encoding='utf-8') as f:
    exec(f.read(), email_extraction.__dict__)

clean_html = email_extraction.clean_html


class TestCleanHtml(unittest.TestCase):
    """Тест-кейсы для функции clean_html."""

    def test_plain_text(self):
        """Проверяет, что простой HTML-текст сохраняется."""
        html = "<p>Hello world</p>"
        result = clean_html(html)
        self.assertEqual(result, "Hello world")

    def test_removes_script_tags(self):
        """Проверяет, что script-теги и их содержимое удаляются."""
        html = "<p>Hello</p><script>alert('xss')</script><p>World</p>"
        result = clean_html(html)
        self.assertNotIn("script", result.lower())
        self.assertNotIn("xss", result)
        self.assertIn("Hello", result)
        self.assertIn("World", result)

    def test_removes_style_tags(self):
        """Проверяет, что style-теги и их содержимое удаляются."""
        html = "<p>Hello</p><style>body { color: red; }</style><p>World</p>"
        result = clean_html(html)
        self.assertNotIn("style", result.lower())
        self.assertNotIn("color: red", result)
        self.assertIn("Hello", result)
        self.assertIn("World", result)

    def test_removes_head_tags(self):
        """Проверяет, что head-теги удаляются."""
        html = "<head><title>Test</title></head><body><p>Hello</p></body>"
        result = clean_html(html)
        self.assertNotIn("head", result.lower())
        self.assertIn("Hello", result)

    def test_removes_title_tags(self):
        """Проверяет, что title-теги удаляются."""
        html = "<title>This is a title</title><p>Main content</p>"
        result = clean_html(html)
        self.assertNotIn("title", result.lower())
        self.assertIn("Main content", result)

    def test_removes_meta_tags(self):
        """Проверяет, что meta-теги удаляются."""
        html = '<meta name="viewport" content="width=device-width"><p>Hello</p>'
        result = clean_html(html)
        self.assertNotIn("meta", result.lower())
        self.assertNotIn("viewport", result.lower())
        self.assertIn("Hello", result)

    def test_complex_html_email(self):
        """Проверяет очистку более сложной HTML-структуры письма."""
        html = """
        <html>
            <head>
                <style>.class { color: blue; }</style>
                <script>alert('test');</script>
            </head>
            <body>
                <h1>Subject Line</h1>
                <p>This is the <strong>main</strong> content.</p>
                <div>
                    <span>Some nested content</span>
                </div>
            </body>
        </html>
        """
        result = clean_html(html)
        # Не должен содержать HTML-теги или скрипты/стили
        self.assertNotIn("script", result.lower())
        self.assertNotIn("style", result.lower())
        self.assertNotIn("color: blue", result)
        # Должен содержать фактический текстовый контент
        self.assertIn("Subject Line", result)
        self.assertIn("main content", result)
        self.assertIn("Some nested content", result)

    def test_removes_extra_whitespace(self):
        """Проверяет, что лишние пробелы и пустые строки удаляются."""
        html = "<p>Hello</p>   <p>World</p>    \n\n\n   <p>Test</p>"
        result = clean_html(html)
        lines = result.split('\n')
        # Фильтруем пустые строки
        non_empty_lines = [line for line in lines if line.strip()]
        # Должно быть 3 строки без пустых строк между ними
        self.assertEqual(len(non_empty_lines), 3)
        self.assertIn("Hello", result)
        self.assertIn("World", result)
        self.assertIn("Test", result)

    def test_preserves_text_structure(self):
        """Проверяет, что базовая структура текста сохраняется."""
        html = "<h1>Header</h1><p>Paragraph 1</p><p>Paragraph 2</p>"
        result = clean_html(html)
        lines = result.strip().split('\n')
        self.assertIn("Header", lines[0])
        self.assertIn("Paragraph 1", lines[1])
        self.assertIn("Paragraph 2", lines[2])

    def test_links_text_preserved(self):
        """Проверяет, что текст ссылки сохраняется даже при удалении href."""
        html = '<a href="https://example.com">Click here</a>'
        result = clean_html(html)
        self.assertIn("Click here", result)

    def test_empty_html(self):
        """Проверяет обработку пустого HTML."""
        result = clean_html("")
        self.assertEqual(result, "")

    def test_html_with_only_tags(self):
        """Проверяет HTML, содержащий только теги для удаления."""
        html = "<script>alert('test');</script><style>body{}</style>"
        result = clean_html(html)
        self.assertEqual(result.strip(), "")

    def test_multiline_text(self):
        """Проверяет корректную обработку многострочного контента."""
        html = """
        <div>
            <p>Line 1</p>
            <p>Line 2</p>
            <p>Line 3</p>
        </div>
        """
        result = clean_html(html)
        self.assertIn("Line 1", result)
        self.assertIn("Line 2", result)
        self.assertIn("Line 3", result)

    def test_nested_tags(self):
        """Проверяет глубоко вложенные HTML-теги."""
        html = "<div><div><div><p>Deep content</p></div></div></div>"
        result = clean_html(html)
        self.assertIn("Deep content", result)
        # Подсчитываем количество вхождений "Deep content" - должно быть только 1
        self.assertEqual(result.count("Deep content"), 1)

    def test_russian_text(self):
        """Проверяет, что русский текст (используемый в проекте) сохраняется."""
        html = "<p>Привет, мир!</p><p>Это тестовое письмо.</p>"
        result = clean_html(html)
        self.assertIn("Привет, мир!", result)
        self.assertIn("Это тестовое письмо.", result)


if __name__ == '__main__':
    unittest.main()
