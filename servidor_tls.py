"""
Servidor TCP com TLS (conexão criptografada)
Trabalho Prático: TCP vs TLS
"""

import socket
import ssl
import os
import time
from datetime import datetime

# Configurações do servidor
HOST = '127.0.0.1'  # localhost
PORT = 5001  # Porta diferente para TLS
BUFFER_SIZE = 4096
DIRETORIO_RECEBIDOS = 'arquivos_recebidos_tls'

# Arquivos de certificado (devem ser gerados antes de executar)
CERTFILE = 'certificado.pem'
KEYFILE = 'chave_privada.pem'


def criar_diretorio():
    """Cria o diretório para salvar os arquivos recebidos."""
    if not os.path.exists(DIRETORIO_RECEBIDOS):
        os.makedirs(DIRETORIO_RECEBIDOS)


def verificar_certificados():
    """Verifica se os certificados existem."""
    if not os.path.exists(CERTFILE) or not os.path.exists(KEYFILE):
        print("[-] ERRO: Certificados não encontrados!")
        print("[*] Execute primeiro: python gerar_certificados.py")
        print(f"[*] Arquivos necessários: {CERTFILE}, {KEYFILE}")
        return False
    return True


def iniciar_servidor():
    """Inicia o servidor TCP com TLS."""
    criar_diretorio()
    
    if not verificar_certificados():
        return
    
    # Cria contexto SSL/TLS
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    contexto.load_cert_chain(certfile=CERTFILE, keyfile=KEYFILE)
    
    # Configurações de segurança
    contexto.minimum_version = ssl.TLSVersion.TLSv1_2
    
    # Cria socket TCP
    servidor = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    servidor.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    
    try:
        servidor.bind((HOST, PORT))
        servidor.listen(5)
        
        print(f"[*] Servidor TLS iniciado em {HOST}:{PORT}")
        print(f"[*] Usando certificado: {CERTFILE}")
        print(f"[*] Versão mínima TLS: TLSv1.2")
        print("[*] Aguardando conexões seguras...")
        print("-" * 50)
        
        while True:
            # Aceita conexão do cliente
            conexao, endereco = servidor.accept()
            print(f"\n[+] Conexão TCP recebida de {endereco}")
            
            tempo_handshake_inicio = time.time()
            
            try:
                # Envolve o socket com TLS
                conexao_segura = contexto.wrap_socket(conexao, server_side=True)
                
                tempo_handshake_fim = time.time()
                tempo_handshake = tempo_handshake_fim - tempo_handshake_inicio
                
                # Informações da conexão TLS
                print(f"[+] Handshake TLS concluído em {tempo_handshake:.4f} segundos")
                print(f"[*] Versão TLS: {conexao_segura.version()}")
                print(f"[*] Cipher: {conexao_segura.cipher()}")
                
                tempo_inicio = time.time()
                dados_totais = b''
                bytes_recebidos = 0
                
                # Recebe o nome do arquivo primeiro
                nome_arquivo = conexao_segura.recv(BUFFER_SIZE).decode('utf-8')
                conexao_segura.send(b'OK')  # Confirmação
                
                print(f"[*] Recebendo arquivo: {nome_arquivo}")
                
                # Recebe os dados do arquivo (criptografados pelo TLS)
                while True:
                    dados = conexao_segura.recv(BUFFER_SIZE)
                    if not dados:
                        break
                    dados_totais += dados
                    bytes_recebidos += len(dados)
                
                tempo_fim = time.time()
                tempo_total = tempo_fim - tempo_inicio
                tempo_total_com_handshake = tempo_fim - tempo_handshake_inicio
                
                # Salva o arquivo
                caminho_arquivo = os.path.join(DIRETORIO_RECEBIDOS, f"tls_{nome_arquivo}")
                with open(caminho_arquivo, 'wb') as f:
                    f.write(dados_totais)
                
                print(f"[+] Arquivo salvo em: {caminho_arquivo}")
                print(f"[*] Bytes recebidos: {bytes_recebidos}")
                print(f"[*] Tempo de handshake TLS: {tempo_handshake:.4f} segundos")
                print(f"[*] Tempo de transferência (sem handshake): {tempo_total:.4f} segundos")
                print(f"[*] Tempo total (com handshake): {tempo_total_com_handshake:.4f} segundos")
                print(f"[*] Taxa de transferência: {bytes_recebidos/tempo_total/1024:.2f} KB/s")
                
                # Log para análise comparativa
                with open('log_tls.txt', 'a', encoding='utf-8') as log:
                    log.write(f"{datetime.now()} | Arquivo: {nome_arquivo} | "
                             f"Bytes: {bytes_recebidos} | Tempo: {tempo_total:.4f}s | "
                             f"Handshake: {tempo_handshake:.4f}s | "
                             f"Cipher: {conexao_segura.cipher()[0]}\n")
                
                conexao_segura.close()
                
            except ssl.SSLError as e:
                print(f"[-] Erro SSL: {e}")
            except Exception as e:
                print(f"[-] Erro ao receber arquivo: {e}")
            finally:
                print(f"[*] Conexão com {endereco} encerrada")
                print("-" * 50)
                
    except KeyboardInterrupt:
        print("\n[*] Servidor encerrado pelo usuário")
    finally:
        servidor.close()


if __name__ == '__main__':
    iniciar_servidor()

