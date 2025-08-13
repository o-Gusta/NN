# 🚀 Início Rápido - Noticiário Nacional (SQLite Edition)

## ⚡ Execução em 2 Passos

### 1. Instale as dependências
```bash
cd backend
pip install -r requirements.txt
cd ..
```

### 2. Execute o sistema
```bash
python run.py
```

**Pronto!** O sistema irá:
- ✅ Criar o banco de dados SQLite automaticamente
- ✅ Iniciar a API em `http://localhost:5000`
- ✅ Iniciar o site em `http://localhost:8000`
- ✅ Buscar notícias do G1 automaticamente
- ✅ Abrir o navegador

## 🎯 Acesso Rápido

- **Site**: http://localhost:8000
- **API**: http://localhost:5000
- **Banco**: `backend/noticias.db` (criado automaticamente)

## 📱 Funcionalidades Principais

- ✅ **Logo NN** em preto e vermelho
- ✅ **Scraping automático** do G1
- ✅ **Busca avançada** por título/conteúdo
- ✅ **Categorias**: Política, Economia, Mundo, etc.
- ✅ **Design responsivo** (mobile + desktop)
- ✅ **SQLite**: Sem necessidade de servidor MySQL
- ✅ **API independente** em Python/Flask

## 🔧 Comandos Úteis

```bash
# Instalar dependências
pip install -r backend/requirements.txt

# Executar apenas o scraper
python backend/g1_scraper.py

# Executar apenas a API
python backend/api.py

# Testar a API
curl http://localhost:5000/api/health
```

## 📊 Banco de Dados SQLite

- **Arquivo**: `backend/noticias.db` (criado automaticamente)
- **Visualizar**: Use DB Browser for SQLite ou SQLite Viewer (VS Code)
- **Backup**: Simplesmente copie o arquivo `noticias.db`

## 🎨 Personalização Rápida

### Cores (styles.css)
- **Vermelho**: `#dc2626`
- **Preto**: `#000000`
- **Gradientes**: Vários preto-vermelho

### Configurações do Scraper (config.py)
- **SCRAPER_MAX_PAGES**: Páginas para buscar
- **SCRAPER_MAX_ARTICLES**: Artigos por execução
- **SCRAPER_DELAY**: Delay entre requisições

## 🚨 Problemas Comuns

| Problema | Solução |
|----------|---------|
| "python não encontrado" | Instale Python ou use `py run.py` |
| "No module named 'flask'" | Execute `pip install -r backend/requirements.txt` |
| "Port 5000 in use" | Mate processo: `lsof -ti:5000 \| xargs kill -9` |
| Frontend não carrega | Verifique se API está rodando |
| Banco não cria | Verifique permissões da pasta `backend` |

## 📞 Suporte Rápido

1. **Logs**: Verifique o terminal onde executou `python run.py`
2. **API**: Teste `http://localhost:5000/api/health`
3. **Banco**: Arquivo `backend/noticias.db` deve existir após primeira execução
4. **Frontend**: Abra console do navegador (F12) para ver erros

## 🔄 Diferenças do MySQL

- ✅ **Sem configuração**: Não precisa instalar ou configurar servidor
- ✅ **Sem senhas**: Não precisa de usuário/senha
- ✅ **Portável**: Banco é um arquivo simples
- ✅ **Rápido**: Ideal para desenvolvimento e testes
- ⚠️ **Limitações**: Menos recursos que MySQL para produção

---

**Pronto!** 🎉 Seu Noticiário Nacional está funcionando com SQLite!

