"""
Cliente TCP sem TLS (texto plano)
Trabalho Prático: TCP vs TLS
"""

import socket
import os
import sys
import time

# Configurações do servidor
HOST = '127.0.0.1'
PORT = 5000
BUFFER_SIZE = 4096


def enviar_arquivo(caminho_arquivo):
    """Envia um arquivo para o servidor TCP sem TLS."""
    
    # Verifica se o arquivo existe
    if not os.path.exists(caminho_arquivo):
        print(f"[-] Erro: Arquivo '{caminho_arquivo}' não encontrado!")
        return False
    
    nome_arquivo = os.path.basename(caminho_arquivo)
    tamanho_arquivo = os.path.getsize(caminho_arquivo)
    
    print(f"[*] Conectando ao servidor TCP em {HOST}:{PORT}")
    print(f"[*] Arquivo a enviar: {nome_arquivo}")
    print(f"[*] Tamanho do arquivo: {tamanho_arquivo} bytes")
    print("-" * 50)
    
    # Cria socket TCP
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        tempo_conexao_inicio = time.time()
        cliente.connect((HOST, PORT))
        tempo_conexao = time.time() - tempo_conexao_inicio
        
        print(f"[+] Conectado ao servidor em {tempo_conexao:.4f} segundos")
        
        # Envia o nome do arquivo
        cliente.send(nome_arquivo.encode('utf-8'))
        resposta = cliente.recv(BUFFER_SIZE)
        
        if resposta != b'OK':
            print("[-] Erro: Servidor não confirmou recebimento do nome")
            return False
        
        # Lê e envia o arquivo
        tempo_envio_inicio = time.time()
        bytes_enviados = 0
        
        with open(caminho_arquivo, 'rb') as f:
            while True:
                dados = f.read(BUFFER_SIZE)
                if not dados:
                    break
                cliente.send(dados)
                bytes_enviados += len(dados)
        
        tempo_envio_fim = time.time()
        tempo_envio = tempo_envio_fim - tempo_envio_inicio
        tempo_total = tempo_envio_fim - tempo_conexao_inicio
        
        print(f"[+] Arquivo enviado com sucesso!")
        print(f"[*] Bytes enviados: {bytes_enviados}")
        print(f"[*] Tempo de conexão: {tempo_conexao:.4f} segundos")
        print(f"[*] Tempo de envio: {tempo_envio:.4f} segundos")
        print(f"[*] Tempo total: {tempo_total:.4f} segundos")
        print(f"[*] Taxa de transferência: {bytes_enviados/tempo_envio/1024:.2f} KB/s")
        print("-" * 50)
        
        # Retorna métricas para comparação
        return {
            'bytes_enviados': bytes_enviados,
            'tempo_conexao': tempo_conexao,
            'tempo_envio': tempo_envio,
            'tempo_total': tempo_total,
            'taxa_transferencia': bytes_enviados/tempo_envio/1024
        }
        
    except ConnectionRefusedError:
        print(f"[-] Erro: Não foi possível conectar ao servidor em {HOST}:{PORT}")
        print("[*] Certifique-se de que o servidor está rodando")
        return False
    except Exception as e:
        print(f"[-] Erro ao enviar arquivo: {e}")
        return False
    finally:
        cliente.close()


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        print("Uso: python cliente_tcp.py <caminho_do_arquivo>")
        print("Exemplo: python cliente_tcp.py arquivo_teste.txt")
        sys.exit(1)
    
    caminho_arquivo = sys.argv[1]
    
    print("=" * 50)
    print("   CLIENTE TCP - ENVIO SEM CRIPTOGRAFIA")
    print("=" * 50)
    print()
    
    resultado = enviar_arquivo(caminho_arquivo)
    
    if resultado:
        print("\n[!] ATENÇÃO: Os dados foram enviados em TEXTO PLANO!")
        print("[!] Qualquer pessoa na rede pode interceptar o conteúdo.")


if __name__ == '__main__':
    main()

