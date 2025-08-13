import requests
from bs4 import BeautifulSoup
import sqlite3
from datetime import datetime
import time
import re
import os

class G1Scraper:
    def __init__(self, db_config):
        self.db_config = db_config
        self.db_path = db_config["database"]
        self.session = requests.Session()
        self.session.headers.update({
            "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36"
        })
    
    def init_database(self):
        """Inicializa o banco de dados SQLite e cria a tabela se não existir"""
        try:
            connection = sqlite3.connect(self.db_path)
            cursor = connection.cursor()
            
            # Cria a tabela se não existir
            cursor.execute("""
                CREATE TABLE IF NOT EXISTS noticias (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    fonte TEXT NOT NULL,
                    titulo TEXT NOT NULL,
                    texto TEXT NOT NULL,
                    palavras_chave TEXT,
                    data_publicacao DATETIME,
                    url TEXT UNIQUE
                )
            """)
            
            connection.commit()
            connection.close()
            print("Banco de dados SQLite inicializado com sucesso!")
            return True
        except Exception as e:
            print(f"Erro ao inicializar banco de dados: {e}")
            return False
    
    def connect_db(self):
        """Conecta ao banco de dados SQLite"""
        try:
            connection = sqlite3.connect(self.db_path)
            return connection
        except Exception as e:
            print(f"Erro ao conectar ao banco de dados: {e}")
            return None
    
    def extract_keywords(self, text, title):
        """Extrai palavras-chave do texto e título"""
        # Remove pontuação e converte para minúsculas
        text_clean = re.sub(r"[^\w\s]", " ", (text + " " + title).lower())
        words = text_clean.split()
        
        # Remove palavras muito comuns (stop words básicas)
        stop_words = {"de", "da", "do", "das", "dos", "a", "o", "as", "os", "e", "em", "para", "com", "por", "que", "se", "na", "no", "um", "uma", "eh", "foi", "sao", "foram", "ter", "tem", "mais", "como", "sobre", "apos", "entre", "durante", "antes", "depois"}
        
        # Filtra palavras com mais de 3 caracteres e que não são stop words
        keywords = [word for word in words if len(word) > 3 and word not in stop_words]
        
        # Conta frequência e pega as mais comuns
        word_count = {}
        for word in keywords:
            word_count[word] = word_count.get(word, 0) + 1
        
        # Ordena por frequência e pega as top 10
        sorted_words = sorted(word_count.items(), key=lambda x: x[1], reverse=True)
        top_keywords = [word[0] for word in sorted_words[:10]]
        
        return ", ".join(top_keywords)
    
    def get_article_content(self, url):
        """Extrai o conteúdo completo de um artigo"""
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            # Tenta encontrar o título
            title_element = soup.find("h1", class_="content-head__title") or soup.find("h1")
            title = title_element.get_text(strip=True) if title_element else "Título não encontrado"
            
            # Tenta encontrar o conteúdo do artigo
            content_div = soup.find("div", class_="mc-article-body") or soup.find("div", class_="content-text__container")
            
            if content_div:
                # Remove scripts e outros elementos desnecessários
                for script in content_div(["script", "style", "figure", "aside"]):
                    script.decompose()
                
                paragraphs = content_div.find_all("p")
                content = " ".join([p.get_text(strip=True) for p in paragraphs if p.get_text(strip=True)])
            else:
                content = "Conteúdo não encontrado"
            
            # Tenta extrair a data de publicação
            date_element = soup.find("time") or soup.find("span", class_="content-publication-data__updated")
            pub_date = None
            if date_element:
                date_text = date_element.get("datetime") or date_element.get_text()
                try:
                    # Tenta diferentes formatos de data
                    if "T" in date_text:
                        pub_date = datetime.fromisoformat(date_text.replace("Z", "+00:00"))
                    else:
                        # Formato brasileiro
                        pub_date = datetime.strptime(date_text.split()[0], "%d/%m/%Y")
                except:
                    pub_date = datetime.now()
            else:
                pub_date = datetime.now()
            
            return {
                "title": title,
                "content": content,
                "pub_date": pub_date,
                "url": url
            }
            
        except Exception as e:
            print(f"Erro ao extrair conteúdo de {url}: {e}")
            return None
    
    def get_g1_articles(self, max_pages=5):
        """Busca artigos do G1"""
        articles = []
        base_url = "https://g1.globo.com"
        
        try:
            # Página principal do G1
            response = self.session.get(base_url, timeout=10)
            response.raise_for_status()
            soup = BeautifulSoup(response.content, "html.parser")
            
            # Encontra links de artigos
            article_links = set()
            
            # Busca por diferentes tipos de links de artigos
            for link in soup.find_all("a", href=True):
                href = link["href"]
                if href.startswith("/") and any(section in href for section in ["/politica/", "/economia/", "/mundo/", "/tecnologia/", "/ciencia/", "/saude/", "/educacao/", "/natureza/"]):
                    full_url = base_url + href
                    article_links.add(full_url)
                elif href.startswith("https://g1.globo.com/") and any(section in href for section in ["/politica/", "/economia/", "/mundo/", "/tecnologia/", "/ciencia/", "/saude/", "/educacao/", "/natureza/"]):
                    article_links.add(href)
            
            # Também busca na seção de últimas notícias
            ultimas_url = "https://g1.globo.com/ultimas-noticias/"
            for page in range(1, max_pages + 1):
                try:
                    page_url = f"{ultimas_url}?page={page}"
                    response = self.session.get(page_url, timeout=10)
                    response.raise_for_status()
                    soup = BeautifulSoup(response.content, "html.parser")
                    
                    for link in soup.find_all("a", href=True):
                        href = link["href"]
                        if href.startswith("https://g1.globo.com/") and "/noticia/" in href:
                            article_links.add(href)
                    
                    time.sleep(1)  # Pausa entre requisições
                except Exception as e:
                    print(f"Erro ao buscar página {page}: {e}")
                    continue
            
            print(f"Encontrados {len(article_links)} links de artigos")
            
            # Extrai conteúdo de cada artigo
            for i, url in enumerate(list(article_links)[:50]):  # Limita a 50 artigos por execução
                print(f"Processando artigo {i+1}/50: {url}")
                article_data = self.get_article_content(url)
                
                if article_data and len(article_data["content"]) > 100:  # Só adiciona se tem conteúdo substancial
                    keywords = self.extract_keywords(article_data["content"], article_data["title"])
                    
                    articles.append({
                        "fonte": "G1",
                        "titulo": article_data["title"],
                        "texto": article_data["content"],
                        "palavras_chave": keywords,
                        "data_publicacao": article_data["pub_date"],
                        "url": article_data["url"]
                    })
                
                time.sleep(2)  # Pausa entre requisições para não sobrecarregar o servidor
            
        except Exception as e:
            print(f"Erro ao buscar artigos do G1: {e}")
        
        return articles
    
    def save_articles_to_db(self, articles):
        """Salva os artigos no banco de dados SQLite"""
        connection = self.connect_db()
        if not connection:
            return False
        
        try:
            cursor = connection.cursor()
            
            saved_count = 0
            for article in articles:
                try:
                    # Verifica se o artigo já existe (por URL)
                    cursor.execute("SELECT id FROM noticias WHERE url = ?", (article["url"],))
                    
                    if cursor.fetchone() is None:  # Artigo não existe
                        cursor.execute("""
                        INSERT INTO noticias (fonte, titulo, texto, palavras_chave, data_publicacao, url)
                        VALUES (?, ?, ?, ?, ?, ?)
                        """, (
                            article["fonte"],
                            article["titulo"],
                            article["texto"],
                            article["palavras_chave"],
                            article["data_publicacao"].isoformat() if article["data_publicacao"] else None,
                            article["url"]
                        ))
                        saved_count += 1
                    
                except Exception as err:
                    print(f"Erro ao inserir artigo: {err}")
                    continue
            
            connection.commit()
            print(f"Salvos {saved_count} novos artigos no banco de dados SQLite")
            return True
            
        except Exception as err:
            print(f"Erro no banco de dados: {err}")
            return False
        finally:
            connection.close()
    
    def run_scraper(self):
        """Executa o scraper completo"""
        print("Iniciando scraper do G1 com SQLite...")
        
        # Inicializa o banco de dados
        if not self.init_database():
            print("Falha ao inicializar banco de dados")
            return
        
        articles = self.get_g1_articles()
        
        if articles:
            print(f"Encontrados {len(articles)} artigos")
            success = self.save_articles_to_db(articles)
            if success:
                print("Scraper executado com sucesso!")
            else:
                print("Erro ao salvar artigos no banco de dados")
        else:
            print("Nenhum artigo encontrado")

if __name__ == "__main__":
    # Configuração do banco de dados SQLite
    from config import DB_CONFIG
    
    scraper = G1Scraper(DB_CONFIG)
    scraper.run_scraper()


