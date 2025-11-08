# Web Scraper

Ein Python-Projekt zum Scrapen von beliebigen Webseiten und Extrahieren des wesentlichen Inhalts. Funktioniert mit Wikipedia, Nachrichtenportalen, Blogs und vielen anderen Webseiten.

## Installation

1. Installieren Sie die benötigten Pakete:
```bash
pip install -r requirements.txt
```

## Verwendung

### GUI-Anwendung (Empfohlen):
```bash
python web_scraper_gui.py
```

Die grafische Benutzeroberfläche ermöglicht es, beliebige Webseiten-Links einzugeben und den Hauptinhalt zu scrapen.

### Als Skript ausführen:
```bash
python web_scraper.py
```

### In eigenem Code verwenden:
```python
from web_scraper import WebScraper

scraper = WebScraper()
result = scraper.get_page_content("https://www.spiegel.de/politik/...")
print(result['title'])
print(result['content'])
```

## Funktionen

### Web Scraper (für beliebige Webseiten):
- `get_page_content(url)`: Ruft den Hauptinhalt einer beliebigen Webseite ab
- Intelligente Content-Extraktion für verschiedene Webseiten-Typen
- Automatische Erkennung von Artikel-Containern
- Filterung von Navigation, Werbung und Footer

### Wikipedia Scraper (spezialisiert):
- `get_page_content(page_title_or_url)`: Ruft den Hauptinhalt einer Wikipedia-Seite ab
- `search_and_scrape(search_term)`: Sucht nach einem Begriff und scraped die erste gefundene Seite

## GUI-Features

- Einfache Eingabe von Webseiten-Links
- Live-Statusanzeige während des Scrapings
- Anzeige von Titel, Inhalt und URL
- Klickbare URL zum Öffnen im Browser
- Threading für nicht-blockierendes Scraping
- Unterstützt beliebige Webseiten (Nachrichtenportale, Blogs, Wikipedia, etc.)

## Unterstützte Webseiten

Der Scraper funktioniert mit:
- **Nachrichtenportale** (Spiegel, Zeit, etc.)
- **Wikipedia** (alle Sprachen)
- **Blogs** und **Artikel-Seiten**
- **Viele weitere Webseiten** mit strukturiertem Content

## Hinweise

- Der Web Scraper extrahiert automatisch den Hauptinhalt und filtert Navigation, Werbung etc. heraus
- Die ersten 20 relevanten Absätze werden extrahiert
- JavaScript-renderte Seiten werden möglicherweise nicht vollständig erkannt
- Bei Problemen wird eine Fehlermeldung angezeigt

