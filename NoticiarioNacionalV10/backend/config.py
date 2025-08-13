# Configurações do banco de dados para SQLite
DB_CONFIG = {
    'database': 'noticias.db'  # Nome do arquivo do banco de dados SQLite
}

# Configurações da API
API_HOST = '0.0.0.0'
API_PORT = 5000
DEBUG_MODE = True

# Configurações do scraper
SCRAPER_MAX_PAGES = 5      # Número máximo de páginas para buscar
SCRAPER_MAX_ARTICLES = 50  # Número máximo de artigos por execução
SCRAPER_DELAY = 2          # Delay entre requisições

