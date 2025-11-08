"""
Wikipedia Scraper - Extrahiert den Hauptinhalt von Wikipedia-Seiten
"""

import requests
from bs4 import BeautifulSoup
import re


class WikipediaScraper:
    """Klasse zum Scrapen von Wikipedia-Seiten"""
    
    def __init__(self):
        self.base_url = "https://de.wikipedia.org/wiki/"
        self.session = requests.Session()
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        })
    
    def get_page_content(self, page_title_or_url):
        """
        Ruft den Hauptinhalt einer Wikipedia-Seite ab
        
        Args:
            page_title_or_url: Der Titel der Wikipedia-Seite (z.B. "Python_(Programmiersprache)")
                              oder eine vollständige URL
        
        Returns:
            dict: Enthält 'title', 'content' und 'url'
        """
        # Prüfen ob es eine vollständige URL ist
        page_title = page_title_or_url  # Fallback
        if page_title_or_url.startswith('http://') or page_title_or_url.startswith('https://'):
            url = page_title_or_url
            # Seitentitel aus URL extrahieren
            if '/wiki/' in url:
                page_title = url.split('/wiki/')[-1]
            else:
                page_title = url.split('/')[-1]
        else:
            # URL erstellen
            page_title = page_title_or_url
            url = self.base_url + page_title
        
        try:
            # Seite abrufen
            response = self.session.get(url)
            response.raise_for_status()
            
            # HTML parsen
            soup = BeautifulSoup(response.content, 'html.parser')
            
            # Titel extrahieren
            title = soup.find('h1', class_='firstHeading')
            title_text = title.get_text() if title else page_title
            
            # Hauptinhalt finden (div mit id="mw-content-text")
            content_div = soup.find('div', id='mw-content-text')
            
            if not content_div:
                return {
                    'title': title_text,
                    'content': 'Kein Inhalt gefunden.',
                    'url': url
                }
            
            # Alle Absätze extrahieren
            paragraphs = content_div.find_all('p', recursive=True)
            
            # Text aus Absätzen sammeln
            content_parts = []
            for p in paragraphs:
                text = p.get_text().strip()
                # Leere Absätze und Navigationshinweise überspringen
                if text and len(text) > 20:  # Mindestlänge für relevante Absätze
                    content_parts.append(text)
            
            # Zusammenfügen
            main_content = '\n\n'.join(content_parts[:10])  # Erste 10 Absätze
            
            return {
                'title': title_text,
                'content': main_content,
                'url': url
            }
            
        except requests.exceptions.RequestException as e:
            return {
                'title': page_title,
                'content': f'Fehler beim Abrufen der Seite: {str(e)}',
                'url': url if 'url' in locals() else page_title_or_url
            }
    
    def search_and_scrape(self, search_term):
        """
        Sucht nach einem Begriff und scraped die erste gefundene Seite
        
        Args:
            search_term: Suchbegriff
        
        Returns:
            dict: Enthält 'title', 'content' und 'url'
        """
        # Wikipedia API für Suche verwenden
        search_url = "https://de.wikipedia.org/api/rest_v1/page/summary/" + search_term
        
        try:
            response = self.session.get(search_url)
            if response.status_code == 200:
                data = response.json()
                # Den vollständigen Inhalt abrufen
                return self.get_page_content(search_term)
            else:
                # Fallback: Direkt versuchen
                return self.get_page_content(search_term)
        except:
            # Fallback: Direkt versuchen
            return self.get_page_content(search_term)


def main():
    """Hauptfunktion für Beispielverwendung"""
    scraper = WikipediaScraper()
    
    print("=== Wikipedia Scraper ===\n")
    
    # Beispiel 1: Direkter Seitenzugriff
    print("Beispiel 1: Python (Programmiersprache)")
    print("-" * 50)
    result = scraper.get_page_content("Python_(Programmiersprache)")
    print(f"Titel: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"\nInhalt (erste 500 Zeichen):\n{result['content'][:500]}...")
    print("\n" + "=" * 50 + "\n")
    
    # Beispiel 2: Weitere Seite
    print("Beispiel 2: Künstliche Intelligenz")
    print("-" * 50)
    result = scraper.get_page_content("Künstliche_Intelligenz")
    print(f"Titel: {result['title']}")
    print(f"URL: {result['url']}")
    print(f"\nInhalt (erste 500 Zeichen):\n{result['content'][:500]}...")
    print("\n" + "=" * 50 + "\n")
    
    # Interaktive Nutzung
    print("Interaktive Nutzung:")
    print("Geben Sie einen Wikipedia-Seitentitel ein (oder 'exit' zum Beenden)")
    while True:
        user_input = input("\nSeitentitel: ").strip()
        if user_input.lower() in ['exit', 'quit', 'q']:
            break
        
        if user_input:
            result = scraper.get_page_content(user_input.replace(' ', '_'))
            print(f"\nTitel: {result['title']}")
            print(f"URL: {result['url']}")
            print(f"\nInhalt:\n{result['content']}")


if __name__ == "__main__":
    main()

