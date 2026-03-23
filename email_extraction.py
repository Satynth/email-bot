from bs4 import BeautifulSoup

def clean_html(html_content: str) -> str:
    """Превращает HTML письма в читаемый текст для нейросети."""
    soup = BeautifulSoup(html_content, "lxml")
    
    # Удаляем скрипты и стили
    for script in soup(["script", "style", "head", "title", "meta", "[document]"]):
        script.extract()

    # Получаем текст
    text = soup.get_text(separator='\n')

    # Убираем лишние пробелы и пустые строки
    lines = (line.strip() for line in text.splitlines())
    chunks = (phrase.strip() for line in lines for phrase in line.split("  "))
    text = '\n'.join(chunk for chunk in chunks if chunk)
    
    return text

