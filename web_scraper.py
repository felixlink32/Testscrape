"""
Web Scraper - Extrahiert den wesentlichen Inhalt von beliebigen Webseiten
"""

import requests
from bs4 import BeautifulSoup
import re
from urllib.parse import urlparse, urljoin


class WebScraper:
    """Klasse zum Scrapen von beliebigen Webseiten"""
    
    def __init__(self):
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
        })
        self.timeout = 10
    
    def _clean_text(self, text):
        """Bereinigt Text von überflüssigen Leerzeichen"""
        if not text:
            return ""
        # Mehrfache Leerzeichen und Zeilenumbrüche reduzieren
        text = re.sub(r'\s+', ' ', text)
        text = re.sub(r'\n\s*\n', '\n\n', text)
        return text.strip()
    
    def _extract_title(self, soup, url):
        """Extrahiert den Seitentitel"""
        # Verschiedene Methoden zum Finden des Titels
        title = None
        
        # 1. Meta-Tag og:title (oft bei Nachrichtenportalen)
        og_title = soup.find('meta', property='og:title')
        if og_title and og_title.get('content'):
            title = og_title.get('content')
        
        # 2. Meta-Tag title
        if not title:
            meta_title = soup.find('meta', {'name': 'title'})
            if meta_title and meta_title.get('content'):
                title = meta_title.get('content')
        
        # 3. HTML title-Tag
        if not title:
            html_title = soup.find('title')
            if html_title:
                title = html_title.get_text()
        
        # 4. H1-Tag
        if not title:
            h1 = soup.find('h1')
            if h1:
                title = h1.get_text()
        
        return self._clean_text(title) if title else "Unbekannter Titel"
    
    def _find_main_content(self, soup):
        """Findet den Hauptinhalt der Seite mit verschiedenen Strategien"""
        
        # Liste von Selektoren für typische Content-Container
        content_selectors = [
            # Artikel-spezifische Selektoren
            'article',
            '[role="main"]',
            '.article-content',
            '.article-body',
            '.post-content',
            '.entry-content',
            '.content',
            '.main-content',
            '.story-body',
            '.article-text',
            # Nachrichtenportale
            '.article',
            '.news-content',
            '.story-content',
            # Blog-spezifisch
            '.post',
            '.blog-post',
            # Generische Container
            'main',
            '#main',
            '#content',
            '.main',
        ]
        
        # Versuche verschiedene Selektoren
        for selector in content_selectors:
            elements = soup.select(selector)
            if elements:
                # Wähle das Element mit dem meisten Text
                best_element = max(elements, key=lambda e: len(e.get_text()))
                text = best_element.get_text()
                if len(text) > 200:  # Mindestlänge für relevanten Inhalt
                    return best_element
        
        # Fallback: Suche nach dem größten Text-Container
        all_divs = soup.find_all(['div', 'section', 'article'])
        if all_divs:
            # Filtere Navigation, Footer, Sidebar etc. aus
            unwanted_classes = ['nav', 'navigation', 'sidebar', 'footer', 'header', 
                              'menu', 'ad', 'advertisement', 'comment', 'social']
            
            candidates = []
            for div in all_divs:
                class_names = ' '.join(div.get('class', [])).lower()
                id_name = (div.get('id') or '').lower()
                
                # Überspringe unerwünschte Bereiche
                if any(unwanted in class_names or unwanted in id_name for unwanted in unwanted_classes):
                    continue
                
                text = div.get_text()
                if len(text) > 200:
                    candidates.append((div, len(text)))
            
            if candidates:
                # Sortiere nach Textlänge und nimm den größten
                candidates.sort(key=lambda x: x[1], reverse=True)
                return candidates[0][0]
        
        return None
    
    def _extract_paragraphs(self, content_element):
        """Extrahiert Absätze aus einem Content-Element"""
        if not content_element:
            return []
        
        paragraphs = []
        
        # Finde alle p-Tags
        p_tags = content_element.find_all('p', recursive=True)
        
        for p in p_tags:
            text = p.get_text().strip()
            text = self._clean_text(text)
            
            # Filtere kurze oder unwichtige Absätze aus
            if len(text) > 50:  # Mindestlänge
                # Filtere Navigationshinweise, Werbung etc.
                unwanted_patterns = [
                    r'^cookie',
                    r'^datenschutz',
                    r'^impressum',
                    r'^newsletter',
                    r'^anmelden',
                    r'^registrieren',
                    r'^weiterlesen',
                    r'^mehr erfahren',
                    r'^zum artikel',
                ]
                
                text_lower = text.lower()
                if not any(re.match(pattern, text_lower) for pattern in unwanted_patterns):
                    paragraphs.append(text)
        
        return paragraphs
    
    def get_page_content(self, url):
        """
        Ruft den Hauptinhalt einer Webseite ab
        
        Args:
            url: Vollständige URL der Webseite
        
        Returns:
            dict: Enthält 'title', 'content' und 'url'
        """
        # URL validieren und normalisieren
        if not url.startswith('http://') and not url.startswith('https://'):
            url = 'https://' + url
        
        try:
            # Seite abrufen
            response = self.session.get(url, timeout=self.timeout)
            response.raise_for_status()
            
            # Encoding bestimmen
            if response.encoding is None or response.encoding == 'ISO-8859-1':
                response.encoding = response.apparent_encoding or 'utf-8'
            
            # HTML parsen
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Unerwünschte Elemente entfernen
            for element in soup.find_all(['script', 'style', 'nav', 'footer', 'header', 
                                        'aside', 'iframe', 'noscript']):
                element.decompose()
            
            # Titel extrahieren
            title = self._extract_title(soup, url)
            
            # Hauptinhalt finden
            main_content = self._find_main_content(soup)
            
            if not main_content:
                # Fallback: Alle p-Tags sammeln
                paragraphs = soup.find_all('p', recursive=True)
                content_parts = []
                for p in paragraphs:
                    text = self._clean_text(p.get_text())
                    if len(text) > 50:
                        content_parts.append(text)
                
                main_text = '\n\n'.join(content_parts[:20])  # Erste 20 Absätze
            else:
                # Absätze aus Hauptinhalt extrahieren
                paragraphs = self._extract_paragraphs(main_content)
                main_text = '\n\n'.join(paragraphs[:20])  # Erste 20 Absätze
            
            if not main_text or len(main_text.strip()) < 50:
                main_text = "Kein ausreichender Inhalt gefunden. Die Seite könnte JavaScript benötigen oder die Struktur ist nicht erkannt worden."
            
            return {
                'title': title,
                'content': main_text,
                'url': url
            }
            
        except requests.exceptions.Timeout:
            return {
                'title': 'Fehler',
                'content': f'Zeitüberschreitung beim Abrufen der Seite: {url}',
                'url': url
            }
        except requests.exceptions.RequestException as e:
            return {
                'title': 'Fehler',
                'content': f'Fehler beim Abrufen der Seite: {str(e)}',
                'url': url
            }
        except Exception as e:
            return {
                'title': 'Fehler',
                'content': f'Ein unerwarteter Fehler ist aufgetreten: {str(e)}',
                'url': url
            }


def main():
    """Hauptfunktion für Beispielverwendung"""
    scraper = WebScraper()
    
    print("=== Web Scraper ===\n")
    
    # Beispiel-URLs
    test_urls = [
        "https://www.spiegel.de/netzwelt/web/a-123456789.html",
        "https://www.zeit.de/digital/index",
    ]
    
    print("Geben Sie eine URL ein (oder 'exit' zum Beenden):")
    while True:
        user_input = input("\nURL: ").strip()
        if user_input.lower() in ['exit', 'quit', 'q']:
            break
        
        if user_input:
            result = scraper.get_page_content(user_input)
            print(f"\nTitel: {result['title']}")
            print(f"URL: {result['url']}")
            print(f"\nInhalt (erste 500 Zeichen):\n{result['content'][:500]}...")


if __name__ == "__main__":
    main()

