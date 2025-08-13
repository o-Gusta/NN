#!/usr/bin/env python3
"""
Script de execução para o Noticiário Nacional com SQLite
Execute este arquivo para iniciar todo o sistema automaticamente
"""

import os
import sys
import subprocess
import time
import webbrowser
from pathlib import Path

def print_banner():
    """Exibe o banner do sistema"""
    print("=" * 60)
    print("NOTICIARIO NACIONAL (NN) - SQLite Edition")
    print("=" * 60)
    print("Sistema de noticias com scraping automatico do G1")
    print("Design: Preto e Vermelho | Logo: NN")
    print("Banco de dados: SQLite (sem necessidade de servidor)")
    print("=" * 60)
    print()

def check_dependencies():
    """Verifica se as dependências estão instaladas"""
    print("Verificando dependencias...")
    
    try:
        import flask
        import requests
        import bs4
        print("Todas as dependencias Python estao instaladas")
        return True
    except ImportError as e:
        print(f"Dependencia faltando: {e}")
        print("Execute: pip install -r backend/requirements.txt")
        return False

def check_database_connection():
    """Verifica conexão com SQLite"""
    print("Verificando conexao com SQLite...")
    
    try:
        # Importa e inicializa o banco de dados
        sys.path.append('backend')
        from api import init_database
        
        if init_database():
            print("Conexao com SQLite OK")
            return True
        else:
            print("Erro ao inicializar banco SQLite")
            return False
    except Exception as e:
        print(f"Erro ao verificar SQLite: {e}")
        return False

def start_api():
    """Inicia a API Flask com SQLite"""
    print("Iniciando API Flask...")
    
    # Muda para o diretório backend
    os.chdir('backend')
    
    # Inicia a API em processo separado
    try:
        process = subprocess.Popen([sys.executable, 'api.py'])
        print("API iniciada com sucesso!")
        print("API rodando em: http://localhost:5000")
        return process
    except Exception as e:
        print(f"Erro ao iniciar API: {e}")
        return None

def start_frontend():
    """Inicia o servidor frontend"""
    print("Iniciando servidor frontend...")
    
    # Volta para o diretório raiz e vai para frontend
    os.chdir('../frontend')
    
    try:
        # Inicia servidor HTTP simples
        process = subprocess.Popen([sys.executable, '-m', 'http.server', '8000'])
        print("Frontend iniciado com sucesso!")
        print("Site disponivel em: http://localhost:8000")
        return process
    except Exception as e:
        print(f"Erro ao iniciar frontend: {e}")
        return None

def run_initial_scraper():
    """Executa o scraper inicial para popular o banco"""
    print("Executando scraper inicial...")
    
    try:
        # Volta para backend
        os.chdir('../backend')
        
        # Executa o scraper
        result = subprocess.run([sys.executable, 'g1_scraper.py'], 
                              capture_output=True, text=True, timeout=300)
        
        if result.returncode == 0:
            print("Scraper executado com sucesso!")
        else:
            print(f"Scraper executado com avisos: {result.stderr}")
            
    except subprocess.TimeoutExpired:
        print("Scraper demorou muito - continuando...")
    except Exception as e:
        print(f"Erro no scraper: {e}")

def open_browser():
    """Abre o navegador automaticamente"""
    print("Abrindo navegador...")
    time.sleep(3)  # Aguarda servidores iniciarem
    
    try:
        webbrowser.open('http://localhost:8000')
        print("Navegador aberto!")
    except Exception as e:
        print(f"Nao foi possivel abrir o navegador: {e}")
        print("Abra manualmente: http://localhost:8000")

def main():
    """Função principal"""
    print_banner()
    
    # Verifica se está no diretório correto
    if not os.path.exists('backend') or not os.path.exists('frontend'):
        print("Execute este script na pasta raiz do projeto NoticiarioNacional")
        sys.exit(1)
    
    # Verificações
    if not check_dependencies():
        print("\nPara instalar as dependencias:")
        print("cd backend")
        print("pip install -r requirements.txt")
        sys.exit(1)
    
    if not check_database_connection():
        sys.exit(1)
    
    print("\nIniciando sistema...")
    
    # Inicia API
    api_process = start_api()
    if not api_process:
        sys.exit(1)
    
    # Aguarda API inicializar
    time.sleep(3)
    
    # Inicia frontend
    frontend_process = start_frontend()
    if not frontend_process:
        api_process.terminate()
        sys.exit(1)
    
    # Executa scraper inicial
    run_initial_scraper()
    
    # Abre navegador
    open_browser()
    
    print("\n" + "=" * 60)
    print("SISTEMA INICIADO COM SUCESSO!")
    print("=" * 60)
    print("API: http://localhost:5000")
    print("Site: http://localhost:8000")
    print("=" * 60)
    print("\nComandos uteis:")
    print("- Ctrl+C: Parar o sistema")
    print("- Atualizar noticias: Clique no botao 'Atualizar' no site")
    print("- Logs da API: Verifique o terminal")
    print("\nSistema rodando... Pressione Ctrl+C para parar")
    
    try:
        # Mantém os processos rodando
        while True:
            time.sleep(1)
            
            # Verifica se os processos ainda estão rodando
            if api_process.poll() is not None:
                print("API parou inesperadamente")
                break
                
            if frontend_process.poll() is not None:
                print("Frontend parou inesperadamente")
                break
                
    except KeyboardInterrupt:
        print("\n\nParando sistema...")
        
        # Para os processos
        if api_process:
            api_process.terminate()
            print("API parada")
            
        if frontend_process:
            frontend_process.terminate()
            print("Frontend parado")
        
        print("Sistema parado com sucesso!")

if __name__ == "__main__":
    main()

