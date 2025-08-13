# Guia de Instalação - Noticiário Nacional

Este guia fornece instruções passo a passo para instalar e configurar o sistema Noticiário Nacional.

## 📋 Pré-requisitos

### Sistema Operacional
- Windows 10/11, macOS 10.14+, ou Linux (Ubuntu 18.04+)

### Software Necessário
- **Python 3.7 ou superior**
- **MySQL Server 8.0 ou superior**
- **Navegador web moderno** (Chrome, Firefox, Safari, Edge)

## 🔧 Instalação Passo a Passo

### Passo 1: Instalar Python

#### Windows:
1. Baixe Python de [python.org](https://python.org)
2. Execute o instalador
3. ✅ Marque "Add Python to PATH"
4. Clique "Install Now"

#### macOS:
```bash
# Usando Homebrew
brew install python3

# Ou baixe de python.org
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install python3 python3-pip
```

### Passo 2: Instalar MySQL

#### Windows:
1. Baixe MySQL Installer de [mysql.com](https://dev.mysql.com/downloads/installer/)
2. Execute o instalador
3. Escolha "Developer Default"
4. Configure senha do root
5. Complete a instalação

#### macOS:
```bash
# Usando Homebrew
brew install mysql
brew services start mysql

# Configure a senha
mysql_secure_installation
```

#### Linux (Ubuntu/Debian):
```bash
sudo apt update
sudo apt install mysql-server
sudo mysql_secure_installation
```

### Passo 3: Configurar o Banco de Dados

1. **Acesse o MySQL**:
```bash
mysql -u root -p
```

2. **Execute o script de criação**:
```sql
CREATE DATABASE IF NOT EXISTS noticiario_nacional;
USE noticiario_nacional;

CREATE TABLE IF NOT EXISTS noticias (
    id INT AUTO_INCREMENT PRIMARY KEY,
    fonte VARCHAR(255) NOT NULL,
    titulo VARCHAR(255) NOT NULL,
    texto TEXT NOT NULL,
    palavras_chave TEXT,
    data_publicacao DATETIME,
    url VARCHAR(255) UNIQUE
);
```

3. **Crie um usuário para a aplicação** (opcional, mas recomendado):
```sql
CREATE USER 'noticiario'@'localhost' IDENTIFIED BY 'senha_segura';
GRANT ALL PRIVILEGES ON noticiario_nacional.* TO 'noticiario'@'localhost';
FLUSH PRIVILEGES;
```

### Passo 4: Baixar e Configurar o Projeto

1. **Extraia os arquivos** do projeto para uma pasta, ex: `C:\NoticiarioNacional` ou `/home/usuario/NoticiarioNacional`

2. **Navegue até a pasta do backend**:
```bash
cd NoticiarioNacional/backend
```

3. **Instale as dependências Python**:
```bash
pip install -r requirements.txt
```

Se der erro, tente:
```bash
pip3 install -r requirements.txt
```

### Passo 5: Configurar as Credenciais

1. **Abra o arquivo `backend/config.py`** no VS Code ou qualquer editor de texto

2. **Edite as configurações do banco**:
```python
DB_CONFIG = {
    'host': 'localhost',
    'user': 'root',  # ou 'noticiario' se criou usuário específico
    'password': 'sua_senha_mysql',
    'database': 'noticiario_nacional'
}
```

3. **Salve o arquivo**

### Passo 6: Testar a Instalação

1. **Teste a conexão com o banco**:
```bash
cd backend
python -c "import mysql.connector; print('MySQL OK')"
```

2. **Teste o scraper**:
```bash
python g1_scraper.py
```

3. **Inicie a API**:
```bash
python api.py
```

Você deve ver:
```
* Running on http://0.0.0.0:5000
```

4. **Teste a API** em outro terminal:
```bash
curl http://localhost:5000/api/health
```

### Passo 7: Abrir o Frontend

1. **Navegue até a pasta frontend**:
```bash
cd ../frontend
```

2. **Opção 1 - Abrir diretamente**:
   - Clique duas vezes em `index.html`

3. **Opção 2 - Servidor local** (recomendado):
```bash
python -m http.server 8000
```
   - Acesse: `http://localhost:8000`

## ✅ Verificação da Instalação

### Checklist de Funcionamento

- [ ] MySQL rodando e acessível
- [ ] Banco `noticiario_nacional` criado
- [ ] Tabela `noticias` criada
- [ ] Dependências Python instaladas
- [ ] API rodando na porta 5000
- [ ] Frontend acessível no navegador
- [ ] Scraper executa sem erros

### Testes Funcionais

1. **Teste o scraper**:
   - Execute `python backend/g1_scraper.py`
   - Verifique se notícias são salvas no banco

2. **Teste a API**:
   - Acesse `http://localhost:5000/api/noticias`
   - Deve retornar JSON com notícias

3. **Teste o frontend**:
   - Abra o site no navegador
   - Clique em "Atualizar" para executar o scraper
   - Teste a busca e navegação

## 🚨 Solução de Problemas Comuns

### Erro: "mysql: command not found"
**Solução**: Adicione MySQL ao PATH do sistema ou use o caminho completo.

### Erro: "Access denied for user"
**Solução**: Verifique usuário e senha em `config.py`.

### Erro: "No module named 'mysql'"
**Solução**: Execute `pip install mysql-connector-python`.

### Erro: "Port 5000 already in use"
**Solução**: 
1. Mate o processo: `lsof -ti:5000 | xargs kill -9`
2. Ou mude a porta em `config.py`

### Frontend não carrega notícias
**Solução**:
1. Verifique se a API está rodando
2. Abra o console do navegador (F12) para ver erros
3. Teste a API diretamente: `http://localhost:5000/api/health`

### Scraper não encontra notícias
**Solução**:
1. Verifique conexão com internet
2. O G1 pode ter mudado - ajuste o scraper
3. Verifique logs de erro

## 🔧 Configurações Avançadas

### Executar como Serviço (Linux)

1. **Crie arquivo de serviço**:
```bash
sudo nano /etc/systemd/system/noticiario.service
```

2. **Adicione o conteúdo**:
```ini
[Unit]
Description=Noticiario Nacional API
After=network.target

[Service]
Type=simple
User=www-data
WorkingDirectory=/caminho/para/NoticiarioNacional/backend
ExecStart=/usr/bin/python3 api.py
Restart=always

[Install]
WantedBy=multi-user.target
```

3. **Ative o serviço**:
```bash
sudo systemctl enable noticiario
sudo systemctl start noticiario
```

### Configurar Proxy Reverso (Nginx)

1. **Instale Nginx**:
```bash
sudo apt install nginx
```

2. **Configure o site**:
```bash
sudo nano /etc/nginx/sites-available/noticiario
```

3. **Adicione a configuração**:
```nginx
server {
    listen 80;
    server_name seu_dominio.com;

    location /api/ {
        proxy_pass http://localhost:5000/api/;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
    }

    location / {
        root /caminho/para/NoticiarioNacional/frontend;
        index index.html;
    }
}
```

4. **Ative o site**:
```bash
sudo ln -s /etc/nginx/sites-available/noticiario /etc/nginx/sites-enabled/
sudo systemctl restart nginx
```

## 📚 Próximos Passos

Após a instalação bem-sucedida:

1. **Leia o README.md** para entender todas as funcionalidades
2. **Configure o scraper** para executar automaticamente (cron)
3. **Personalize o design** editando os arquivos CSS
4. **Adicione novas fontes** de notícias se desejar

## 🆘 Suporte

Se encontrar problemas:

1. Verifique os logs de erro
2. Consulte a seção de solução de problemas
3. Teste cada componente individualmente
4. Verifique se todas as dependências estão instaladas

---

**Instalação concluída!** 🎉 Seu Noticiário Nacional está pronto para uso!

