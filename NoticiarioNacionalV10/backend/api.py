from flask import Flask, jsonify, request
from flask_cors import CORS
import sqlite3
from datetime import datetime
import threading
import time
import os

app = Flask(__name__)
CORS(app)  # Permite requisições de qualquer origem

# Configuração do banco de dados SQLite
from config import DB_CONFIG
DB_PATH = DB_CONFIG["database"]

def init_database():
    """Inicializa o banco de dados SQLite"""
    try:
        connection = sqlite3.connect(DB_PATH)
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
        print("Banco de dados SQLite inicializado!")
        return True
    except Exception as e:
        print(f"Erro ao inicializar banco: {e}")
        return False

def connect_db():
    """Conecta ao banco de dados SQLite"""
    try:
        connection = sqlite3.connect(DB_PATH)
        connection.row_factory = sqlite3.Row  # Para retornar resultados como dicionários
        return connection
    except Exception as err:
        print(f"Erro ao conectar ao banco de dados: {err}")
        return None

@app.route("/api/noticias", methods=["GET"])
def get_noticias():
    """Retorna todas as notícias ordenadas por data (mais recentes primeiro)"""
    connection = connect_db()
    if not connection:
        return jsonify({"error": "Erro de conexão com o banco de dados"}), 500
    
    try:
        cursor = connection.cursor()
        
        # Parâmetros de paginação
        page = request.args.get("page", 1, type=int)
        per_page = request.args.get("per_page", 20, type=int)
        search = request.args.get("search", "", type=str)
        
        # Query base
        base_query = """
        SELECT id, fonte, titulo, texto, palavras_chave, data_publicacao, url
        FROM noticias
        """
        
        # Adiciona filtro de busca se fornecido
        params = []
        if search:
            base_query += " WHERE titulo LIKE ? OR texto LIKE ? OR palavras_chave LIKE ?"
            search_param = f"%{search}%"
            params = [search_param, search_param, search_param]
        
        # Adiciona ordenação e paginação
        base_query += " ORDER BY data_publicacao DESC LIMIT ? OFFSET ?"
        params.extend([per_page, (page - 1) * per_page])
        
        cursor.execute(base_query, params)
        rows = cursor.fetchall()
        
        # Converte para lista de dicionários
        noticias = []
        for row in rows:
            noticia = dict(row)
            noticias.append(noticia)
        
        # Conta total de registros para paginação
        count_query = "SELECT COUNT(*) as total FROM noticias"
        if search:
            cursor.execute(count_query + " WHERE titulo LIKE ? OR texto LIKE ? OR palavras_chave LIKE ?", 
                         [search_param, search_param, search_param])
        else:
            cursor.execute(count_query)
        
        total = cursor.fetchone()["total"]
        
        return jsonify({
            "noticias": noticias,
            "total": total,
            "page": page,
            "per_page": per_page,
            "total_pages": (total + per_page - 1) // per_page
        })
        
    except Exception as err:
        return jsonify({"error": f"Erro no banco de dados: {err}"}), 500
    finally:
        connection.close()

@app.route("/api/noticia/<int:noticia_id>", methods=["GET"])
def get_noticia(noticia_id):
    """Retorna uma notícia específica pelo ID"""
    connection = connect_db()
    if not connection:
        return jsonify({"error": "Erro de conexão com o banco de dados"}), 500
    
    try:
        cursor = connection.cursor()
        
        query = """
        SELECT id, fonte, titulo, texto, palavras_chave, data_publicacao, url
        FROM noticias WHERE id = ?
        """
        cursor.execute(query, (noticia_id,))
        row = cursor.fetchone()
        
        if not row:
            return jsonify({"error": "Notícia não encontrada"}), 404
        
        noticia = dict(row)
        return jsonify(noticia)
        
    except Exception as err:
        return jsonify({"error": f"Erro no banco de dados: {err}"}), 500
    finally:
        connection.close()

@app.route("/api/scraper/run", methods=["POST"])
def run_scraper():
    """Executa o scraper do G1 em background"""
    def scraper_task():
        try:
            from g1_scraper import G1Scraper
            scraper = G1Scraper(DB_CONFIG)
            scraper.run_scraper()
        except Exception as e:
            print(f"Erro no scraper: {e}")
    
    # Executa o scraper em uma thread separada para não bloquear a API
    thread = threading.Thread(target=scraper_task)
    thread.daemon = True
    thread.start()
    
    return jsonify({"message": "Scraper iniciado em background"})

@app.route("/api/stats", methods=["GET"])
def get_stats():
    """Retorna estatísticas do banco de dados"""
    connection = connect_db()
    if not connection:
        return jsonify({"error": "Erro de conexão com o banco de dados"}), 500
    
    try:
        cursor = connection.cursor()
        
        # Total de notícias
        cursor.execute("SELECT COUNT(*) as total FROM noticias")
        total = cursor.fetchone()["total"]
        
        # Notícias por fonte
        cursor.execute("SELECT fonte, COUNT(*) as count FROM noticias GROUP BY fonte")
        por_fonte = [dict(row) for row in cursor.fetchall()]
        
        # Últimas notícias adicionadas (últimos 7 dias)
        cursor.execute("""
        SELECT DATE(data_publicacao) as data, COUNT(*) as count 
        FROM noticias 
        WHERE data_publicacao >= date("now", "-7 days")
        GROUP BY DATE(data_publicacao)
        ORDER BY data DESC
        """)
        ultimos_dias = [dict(row) for row in cursor.fetchall()]
        
        return jsonify({
            "total_noticias": total,
            "por_fonte": por_fonte,
            "ultimos_7_dias": ultimos_dias
        })
        
    except Exception as err:
        return jsonify({"error": f"Erro no banco de dados: {err}"}), 500
    finally:
        connection.close()

@app.route("/api/health", methods=["GET"])
def health_check():
    """Verifica se a API está funcionando"""
    # Verifica se o banco de dados existe e está acessível
    try:
        connection = connect_db()
        if connection:
            connection.close()
            db_status = "OK"
        else:
            db_status = "ERROR"
    except:
        db_status = "ERROR"
    
    return jsonify({
        "status": "OK", 
        "timestamp": datetime.now().isoformat(),
        "database": db_status,
        "database_file": DB_PATH
    })

if __name__ == "__main__":
    print("Iniciando API com SQLite...")
    
    # Inicializa o banco de dados
    if init_database():
        print(f"Banco de dados: {os.path.abspath(DB_PATH)}")
        app.run(host="0.0.0.0", port=5000, debug=True)
    else:
        print("Falha ao inicializar banco de dados. Encerrando...")


