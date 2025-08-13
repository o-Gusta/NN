# Noticiário Nacional (NN) - SQLite Edition

Sistema completo de notícias com scraping automático do G1, usando SQLite como banco de dados.

## Características

- **Design:** Preto e vermelho com logo NN
- **Scraping:** Busca automática de notícias do G1
- **Banco de dados:** SQLite (arquivo local, sem servidor)
- **Interface:** Responsiva com busca e filtros
- **API:** Flask para comunicação frontend-backend

## Estrutura do Projeto

```
NoticiarioNacional/
├── run.py                 # Script principal de execução
├── backend/
│   ├── api.py            # API Flask
│   ├── g1_scraper.py     # Scraper do G1
│   ├── config.py         # Configurações
│   ├── requirements.txt  # Dependências Python
│   └── noticias.db       # Banco SQLite (criado automaticamente)
├── frontend/
│   ├── index.html        # Página principal
│   ├── styles.css        # Estilos CSS
│   └── script.js         # JavaScript
└── README.md             # Este arquivo
```

## Como Usar

### 1. Instalar Dependências

```bash
cd backend
pip install -r requirements.txt
cd ..
```

### 2. Executar o Sistema

```bash
python run.py
```

O script `run.py` irá:
- Verificar dependências
- Inicializar o banco SQLite
- Iniciar a API (porta 5000)
- Iniciar o frontend (porta 8000)
- Executar o scraper inicial
- Abrir o navegador automaticamente

### 3. Acessar o Site

O site estará disponível em: http://localhost:8000

## Funcionalidades

- **Busca de notícias:** Por título, conteúdo ou palavras-chave
- **Filtros por categoria:** Política, Economia, Mundo, etc.
- **Ordenação:** Notícias mais recentes primeiro
- **Atualização:** Botão para executar novo scraping
- **Responsivo:** Funciona em desktop e mobile

## API Endpoints

- `GET /api/noticias` - Lista notícias com paginação
- `GET /api/noticia/<id>` - Detalhes de uma notícia
- `GET /api/stats` - Estatísticas do banco
- `POST /api/scraper/run` - Executa scraper
- `GET /api/health` - Status da API

## Banco de Dados

O SQLite cria automaticamente o arquivo `backend/noticias.db` com a tabela:

```sql
CREATE TABLE noticias (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    fonte TEXT NOT NULL,
    titulo TEXT NOT NULL,
    texto TEXT NOT NULL,
    palavras_chave TEXT,
    data_publicacao DATETIME,
    url TEXT UNIQUE
);
```

## Comandos Úteis

- **Parar sistema:** Ctrl+C no terminal
- **Ver banco:** Use DB Browser for SQLite
- **Logs:** Verifique o terminal onde executou `run.py`

## Requisitos

- Python 3.7+
- Conexão com internet (para scraping)
- Navegador web moderno

## Solução de Problemas

### Erro "Permission denied"
- Execute como administrador ou mude para pasta com permissão de escrita

### Erro "Module not found"
- Instale as dependências: `pip install -r backend/requirements.txt`

### Site não carrega notícias
- Verifique se a API está rodando na porta 5000
- Verifique se o arquivo `noticias.db` foi criado em `backend/`

### Scraper não funciona
- Verifique conexão com internet
- O G1 pode ter mudado a estrutura do site

## Tecnologias Utilizadas

- **Backend:** Python, Flask, SQLite
- **Frontend:** HTML5, CSS3, JavaScript
- **Scraping:** BeautifulSoup, Requests
- **Banco:** SQLite (sem servidor)

## Licença

Este projeto é para fins educacionais e de demonstração.

