"""
Cliente TCP com TLS (conexão criptografada)
Trabalho Prático: TCP vs TLS
"""

import socket
import ssl
import os
import sys
import time

# Configurações do servidor
HOST = '127.0.0.1'
PORT = 5001  # Porta do servidor TLS
BUFFER_SIZE = 4096

# Arquivo de certificado do servidor (para validação)
CERTFILE = 'certificado.pem'


def enviar_arquivo(caminho_arquivo):
    """Envia um arquivo para o servidor TCP com TLS."""
    
    # Verifica se o arquivo existe
    if not os.path.exists(caminho_arquivo):
        print(f"[-] Erro: Arquivo '{caminho_arquivo}' não encontrado!")
        return False
    
    # Verifica se o certificado existe
    if not os.path.exists(CERTFILE):
        print(f"[-] Erro: Certificado '{CERTFILE}' não encontrado!")
        print("[*] Execute primeiro: python gerar_certificados.py")
        return False
    
    nome_arquivo = os.path.basename(caminho_arquivo)
    tamanho_arquivo = os.path.getsize(caminho_arquivo)
    
    print(f"[*] Conectando ao servidor TLS em {HOST}:{PORT}")
    print(f"[*] Arquivo a enviar: {nome_arquivo}")
    print(f"[*] Tamanho do arquivo: {tamanho_arquivo} bytes")
    print("-" * 50)
    
    # Cria contexto SSL/TLS
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    
    # Para ambiente de teste, usamos certificado autoassinado
    # Em produção, deve-se usar certificados válidos de uma CA confiável
    contexto.check_hostname = False
    contexto.verify_mode = ssl.CERT_REQUIRED
    contexto.load_verify_locations(CERTFILE)
    
    # Configurações de segurança
    contexto.minimum_version = ssl.TLSVersion.TLSv1_2
    
    # Cria socket TCP
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        tempo_conexao_inicio = time.time()
        cliente.connect((HOST, PORT))
        tempo_conexao_tcp = time.time() - tempo_conexao_inicio
        
        print(f"[+] Conexão TCP estabelecida em {tempo_conexao_tcp:.4f} segundos")
        
        # Realiza handshake TLS
        tempo_handshake_inicio = time.time()
        cliente_seguro = contexto.wrap_socket(cliente, server_hostname=HOST)
        tempo_handshake = time.time() - tempo_handshake_inicio
        
        print(f"[+] Handshake TLS concluído em {tempo_handshake:.4f} segundos")
        print(f"[*] Versão TLS: {cliente_seguro.version()}")
        print(f"[*] Cipher utilizado: {cliente_seguro.cipher()}")
        
        # Envia o nome do arquivo
        cliente_seguro.send(nome_arquivo.encode('utf-8'))
        resposta = cliente_seguro.recv(BUFFER_SIZE)
        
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
                cliente_seguro.send(dados)
                bytes_enviados += len(dados)
        
        tempo_envio_fim = time.time()
        tempo_envio = tempo_envio_fim - tempo_envio_inicio
        tempo_total = tempo_envio_fim - tempo_conexao_inicio
        tempo_com_handshake = tempo_handshake + tempo_envio
        
        print(f"\n[+] Arquivo enviado com sucesso (CRIPTOGRAFADO)!")
        print(f"[*] Bytes enviados: {bytes_enviados}")
        print(f"[*] Tempo de conexão TCP: {tempo_conexao_tcp:.4f} segundos")
        print(f"[*] Tempo de handshake TLS: {tempo_handshake:.4f} segundos")
        print(f"[*] Tempo de envio (dados): {tempo_envio:.4f} segundos")
        print(f"[*] Tempo total: {tempo_total:.4f} segundos")
        print(f"[*] Taxa de transferência: {bytes_enviados/tempo_envio/1024:.2f} KB/s")
        print("-" * 50)
        
        # Retorna métricas para comparação
        return {
            'bytes_enviados': bytes_enviados,
            'tempo_conexao_tcp': tempo_conexao_tcp,
            'tempo_handshake': tempo_handshake,
            'tempo_envio': tempo_envio,
            'tempo_total': tempo_total,
            'taxa_transferencia': bytes_enviados/tempo_envio/1024,
            'versao_tls': cliente_seguro.version(),
            'cipher': cliente_seguro.cipher()
        }
        
    except ssl.SSLCertVerificationError as e:
        print(f"[-] Erro de verificação de certificado: {e}")
        return False
    except ssl.SSLError as e:
        print(f"[-] Erro SSL: {e}")
        return False
    except ConnectionRefusedError:
        print(f"[-] Erro: Não foi possível conectar ao servidor em {HOST}:{PORT}")
        print("[*] Certifique-se de que o servidor TLS está rodando")
        return False
    except Exception as e:
        print(f"[-] Erro ao enviar arquivo: {e}")
        return False
    finally:
        cliente.close()


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        print("Uso: python cliente_tls.py <caminho_do_arquivo>")
        print("Exemplo: python cliente_tls.py arquivo_teste.txt")
        sys.exit(1)
    
    caminho_arquivo = sys.argv[1]
    
    print("=" * 50)
    print("   CLIENTE TLS - ENVIO COM CRIPTOGRAFIA")
    print("=" * 50)
    print()
    
    resultado = enviar_arquivo(caminho_arquivo)
    
    if resultado:
        print("\n[+] SEGURO: Os dados foram enviados CRIPTOGRAFADOS!")
        print(f"[+] Protocolo: {resultado['versao_tls']}")
        print(f"[+] Cifra: {resultado['cipher'][0]}")


if __name__ == '__main__':
    main()

