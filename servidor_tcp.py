"""
Servidor TCP sem TLS (texto plano)
Trabalho Prático: TCP vs TLS
"""

import socket
import os
import time
from datetime import datetime

# Configurações do servidor
HOST = '127.0.0.1'  # localhost
PORT = 5000
BUFFER_SIZE = 4096
DIRETORIO_RECEBIDOS = 'arquivos_recebidos_tcp'


def criar_diretorio():
    """Cria o diretório para salvar os arquivos recebidos."""
    if not os.path.exists(DIRETORIO_RECEBIDOS):
        os.makedirs(DIRETORIO_RECEBIDOS)


def iniciar_servidor():
    """Inicia o servidor TCP sem TLS."""
    criar_diretorio()
    
    # Cria socket TCP
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        servidor.bind((HOST, PORT))
        servidor.listen(5)
        print(f"[*] Servidor TCP (sem TLS) iniciado em {HOST}:{PORT}")
        print("[*] Aguardando conexões...")
        print("-" * 50)
        
        while True:
            # Aceita conexão do cliente
            conexao, endereco = servidor.accept()
            print(f"\n[+] Conexão recebida de {endereco}")
            
            tempo_inicio = time.time()
            dados_totais = b''
            bytes_recebidos = 0
            
            try:
                # Recebe o nome do arquivo primeiro
                nome_arquivo = conexao.recv(BUFFER_SIZE).decode('utf-8')
                conexao.send(b'OK')  # Confirmação
                
                print(f"[*] Recebendo arquivo: {nome_arquivo}")
                
                # Recebe os dados do arquivo
                while True:
                    dados = conexao.recv(BUFFER_SIZE)
                    if not dados:
                        break
                    dados_totais += dados
                    bytes_recebidos += len(dados)
                
                tempo_fim = time.time()
                tempo_total = tempo_fim - tempo_inicio
                
                # Salva o arquivo
                caminho_arquivo = os.path.join(DIRETORIO_RECEBIDOS, f"tcp_{nome_arquivo}")
                with open(caminho_arquivo, 'wb') as f:
                    f.write(dados_totais)
                
                print(f"[+] Arquivo salvo em: {caminho_arquivo}")
                print(f"[*] Bytes recebidos: {bytes_recebidos}")
                print(f"[*] Tempo de transferência: {tempo_total:.4f} segundos")
                print(f"[*] Taxa de transferência: {bytes_recebidos/tempo_total/1024:.2f} KB/s")
                
                # Log para análise
                with open('log_tcp.txt', 'a', encoding='utf-8') as log:
                    log.write(f"{datetime.now()} | Arquivo: {nome_arquivo} | "
                             f"Bytes: {bytes_recebidos} | Tempo: {tempo_total:.4f}s\n")
                
            except Exception as e:
                print(f"[-] Erro ao receber arquivo: {e}")
            finally:
                conexao.close()
                print(f"[*] Conexão com {endereco} encerrada")
                print("-" * 50)
                
    except KeyboardInterrupt:
        print("\n[*] Servidor encerrado pelo usuário")
    finally:
        servidor.close()


if __name__ == '__main__':
    iniciar_servidor()

