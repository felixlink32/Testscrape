"""
Web Scraper GUI - Grafische Benutzeroberfläche für den Web Scraper
"""

import tkinter as tk
from tkinter import ttk, scrolledtext, messagebox
import threading
from urllib.parse import urlparse
from web_scraper import WebScraper


class WebScraperGUI:
    """GUI-Klasse für den Web Scraper"""
    
    def __init__(self, root):
        self.root = root
        self.root.title("Web Scraper")
        self.root.geometry("900x700")
        self.root.resizable(True, True)
        
        self.scraper = WebScraper()
        
        self.setup_ui()
    
    def setup_ui(self):
        """Erstellt die Benutzeroberfläche"""
        
        # Hauptcontainer
        main_frame = ttk.Frame(self.root, padding="10")
        main_frame.grid(row=0, column=0, sticky=(tk.W, tk.E, tk.N, tk.S))
        
        # Grid-Konfiguration für Responsive Design
        self.root.columnconfigure(0, weight=1)
        self.root.rowconfigure(0, weight=1)
        main_frame.columnconfigure(1, weight=1)
        main_frame.rowconfigure(2, weight=1)
        
        # Titel
        title_label = ttk.Label(
            main_frame, 
            text="Web Scraper", 
            font=("Arial", 16, "bold")
        )
        title_label.grid(row=0, column=0, columnspan=3, pady=(0, 20))
        
        # Eingabefeld für URL
        url_label = ttk.Label(main_frame, text="Webseiten-Link:")
        url_label.grid(row=1, column=0, sticky=tk.W, pady=5)
        
        self.url_entry = ttk.Entry(main_frame, width=60, font=("Arial", 10))
        self.url_entry.grid(row=1, column=1, sticky=(tk.W, tk.E), pady=5, padx=(10, 5))
        self.url_entry.bind('<Return>', lambda e: self.scrape_page())
        
        # Beispiel-Text
        example_text = "z.B. https://www.spiegel.de/politik/..."
        example_label = ttk.Label(
            main_frame, 
            text=example_text, 
            font=("Arial", 8), 
            foreground="gray"
        )
        example_label.grid(row=1, column=2, sticky=tk.W, pady=5, padx=(0, 10))
        
        # Scrape-Button
        self.scrape_button = ttk.Button(
            main_frame, 
            text="Seite scrapen", 
            command=self.scrape_page,
            width=20
        )
        self.scrape_button.grid(row=2, column=0, columnspan=3, pady=10)
        
        # Statusanzeige
        self.status_label = ttk.Label(
            main_frame, 
            text="Bereit", 
            foreground="green"
        )
        self.status_label.grid(row=3, column=0, columnspan=3, pady=5)
        
        # Titel-Anzeige
        self.title_label = ttk.Label(
            main_frame, 
            text="", 
            font=("Arial", 12, "bold"),
            wraplength=800
        )
        self.title_label.grid(row=4, column=0, columnspan=3, pady=(10, 5), sticky=tk.W)
        
        # Ausgabebereich für Inhalt
        content_label = ttk.Label(main_frame, text="Inhalt:")
        content_label.grid(row=5, column=0, columnspan=3, sticky=tk.W, pady=(10, 5))
        
        self.content_text = scrolledtext.ScrolledText(
            main_frame, 
            width=100, 
            height=25,
            wrap=tk.WORD,
            font=("Arial", 10)
        )
        self.content_text.grid(row=6, column=0, columnspan=3, sticky=(tk.W, tk.E, tk.N, tk.S), pady=5)
        
        # URL-Anzeige
        self.url_display_label = ttk.Label(
            main_frame, 
            text="", 
            font=("Arial", 9),
            foreground="blue",
            cursor="hand2"
        )
        self.url_display_label.grid(row=7, column=0, columnspan=3, pady=5, sticky=tk.W)
        self.url_display_label.bind("<Button-1>", self.open_url)
        self.current_url = ""
    
    def validate_url(self, url):
        """Validiert ob es sich um eine gültige URL handelt"""
        if not url:
            return False
        
        # Wenn kein http/https, füge es hinzu
        if not url.startswith('http://') and not url.startswith('https://'):
            return True  # Wird automatisch hinzugefügt
        
        try:
            result = urlparse(url)
            return all([result.scheme, result.netloc])
        except:
            return False
    
    def scrape_page(self):
        """Startet das Scrapen der Seite in einem separaten Thread"""
        url_input = self.url_entry.get().strip()
        
        if not url_input:
            messagebox.showwarning("Warnung", "Bitte geben Sie einen Webseiten-Link ein.")
            return
        
        if not self.validate_url(url_input):
            messagebox.showerror(
                "Fehler", 
                "Bitte geben Sie eine gültige URL ein.\n"
                "Beispiel: https://www.spiegel.de/politik/..."
            )
            return
        
        # UI für Scraping vorbereiten
        self.scrape_button.config(state='disabled')
        self.status_label.config(text="Scraping läuft...", foreground="orange")
        self.content_text.delete(1.0, tk.END)
        self.title_label.config(text="")
        self.url_display_label.config(text="")
        self.content_text.insert(1.0, "Lade Seite...")
        
        # Scraping in separatem Thread starten
        thread = threading.Thread(target=self.scrape_worker, args=(url_input,))
        thread.daemon = True
        thread.start()
    
    def scrape_worker(self, url_input):
        """Worker-Thread für das Scraping"""
        try:
            result = self.scraper.get_page_content(url_input)
            
            # UI im Hauptthread aktualisieren
            self.root.after(0, self.update_ui, result)
        except Exception as e:
            error_result = {
                'title': 'Fehler',
                'content': f'Ein unerwarteter Fehler ist aufgetreten: {str(e)}',
                'url': url_input
            }
            self.root.after(0, self.update_ui, error_result)
    
    def update_ui(self, result):
        """Aktualisiert die UI mit den Scraping-Ergebnissen"""
        # Titel anzeigen
        self.title_label.config(text=result.get('title', 'Unbekannter Titel'))
        
        # Inhalt anzeigen
        self.content_text.delete(1.0, tk.END)
        content = result.get('content', 'Kein Inhalt gefunden.')
        self.content_text.insert(1.0, content)
        
        # URL anzeigen
        url = result.get('url', '')
        self.current_url = url
        if url:
            self.url_display_label.config(text=f"URL: {url}")
        else:
            self.url_display_label.config(text="")
        
        # Status aktualisieren
        content_text = result.get('content', '')
        if 'Fehler' in content_text or 'Kein ausreichender Inhalt' in content_text:
            self.status_label.config(text="Fehler oder unvollständiger Inhalt", foreground="red")
        else:
            self.status_label.config(text="Scraping abgeschlossen", foreground="green")
        
        # Button wieder aktivieren
        self.scrape_button.config(state='normal')
    
    def open_url(self, event):
        """Öffnet die URL im Standard-Browser"""
        if self.current_url:
            import webbrowser
            webbrowser.open(self.current_url)


def main():
    """Hauptfunktion zum Starten der GUI"""
    root = tk.Tk()
    app = WebScraperGUI(root)
    root.mainloop()


if __name__ == "__main__":
    main()

