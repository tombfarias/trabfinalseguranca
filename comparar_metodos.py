"""
Script para comparar automaticamente TCP vs TLS
Trabalho Prático: TCP vs TLS

Este script executa múltiplos envios usando ambos os métodos
e gera um relatório comparativo de performance.
"""

import socket
import ssl
import os
import sys
import time
import statistics
from datetime import datetime

# Configurações
HOST = '127.0.0.1'
PORT_TCP = 5000
PORT_TLS = 5001
BUFFER_SIZE = 4096
CERTFILE = 'certificado.pem'


def enviar_tcp(caminho_arquivo):
    """Envia arquivo via TCP sem TLS e retorna métricas."""
    nome_arquivo = os.path.basename(caminho_arquivo)
    
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        tempo_inicio = time.time()
        cliente.connect((HOST, PORT_TCP))
        tempo_conexao = time.time() - tempo_inicio
        
        # Envia nome do arquivo
        cliente.send(nome_arquivo.encode('utf-8'))
        cliente.recv(BUFFER_SIZE)  # Aguarda OK
        
        # Envia dados
        tempo_envio_inicio = time.time()
        bytes_enviados = 0
        
        with open(caminho_arquivo, 'rb') as f:
            while True:
                dados = f.read(BUFFER_SIZE)
                if not dados:
                    break
                cliente.send(dados)
                bytes_enviados += len(dados)
        
        tempo_envio = time.time() - tempo_envio_inicio
        tempo_total = time.time() - tempo_inicio
        
        return {
            'sucesso': True,
            'bytes': bytes_enviados,
            'tempo_conexao': tempo_conexao,
            'tempo_handshake': 0,  # Não tem handshake TLS
            'tempo_envio': tempo_envio,
            'tempo_total': tempo_total
        }
        
    except Exception as e:
        return {'sucesso': False, 'erro': str(e)}
    finally:
        cliente.close()


def enviar_tls(caminho_arquivo):
    """Envia arquivo via TLS e retorna métricas."""
    nome_arquivo = os.path.basename(caminho_arquivo)
    
    contexto = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
    contexto.check_hostname = False
    contexto.verify_mode = ssl.CERT_REQUIRED
    contexto.load_verify_locations(CERTFILE)
    contexto.minimum_version = ssl.TLSVersion.TLSv1_2
    
    cliente = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    
    try:
        tempo_inicio = time.time()
        cliente.connect((HOST, PORT_TLS))
        tempo_conexao = time.time() - tempo_inicio
        
        tempo_handshake_inicio = time.time()
        cliente_seguro = contexto.wrap_socket(cliente, server_hostname=HOST)
        tempo_handshake = time.time() - tempo_handshake_inicio
        
        # Envia nome do arquivo
        cliente_seguro.send(nome_arquivo.encode('utf-8'))
        cliente_seguro.recv(BUFFER_SIZE)  # Aguarda OK
        
        # Envia dados
        tempo_envio_inicio = time.time()
        bytes_enviados = 0
        
        with open(caminho_arquivo, 'rb') as f:
            while True:
                dados = f.read(BUFFER_SIZE)
                if not dados:
                    break
                cliente_seguro.send(dados)
                bytes_enviados += len(dados)
        
        tempo_envio = time.time() - tempo_envio_inicio
        tempo_total = time.time() - tempo_inicio
        
        versao_tls = cliente_seguro.version()
        cipher = cliente_seguro.cipher()
        
        cliente_seguro.close()
        
        return {
            'sucesso': True,
            'bytes': bytes_enviados,
            'tempo_conexao': tempo_conexao,
            'tempo_handshake': tempo_handshake,
            'tempo_envio': tempo_envio,
            'tempo_total': tempo_total,
            'versao_tls': versao_tls,
            'cipher': cipher
        }
        
    except Exception as e:
        return {'sucesso': False, 'erro': str(e)}
    finally:
        cliente.close()


def executar_comparacao(caminho_arquivo, num_envios=5):
    """Executa múltiplos envios e compara os resultados."""
    
    print("=" * 60)
    print("   COMPARAÇÃO DE PERFORMANCE: TCP vs TLS")
    print("=" * 60)
    print()
    
    if not os.path.exists(caminho_arquivo):
        print(f"[-] Arquivo '{caminho_arquivo}' não encontrado!")
        return
    
    tamanho = os.path.getsize(caminho_arquivo)
    print(f"[*] Arquivo: {caminho_arquivo}")
    print(f"[*] Tamanho: {tamanho} bytes")
    print(f"[*] Número de envios: {num_envios}")
    print()
    
    # Resultados TCP
    print("-" * 60)
    print("Testando TCP (sem TLS)...")
    print("-" * 60)
    
    resultados_tcp = []
    for i in range(num_envios):
        print(f"  Envio {i+1}/{num_envios}...", end=" ")
        resultado = enviar_tcp(caminho_arquivo)
        if resultado['sucesso']:
            resultados_tcp.append(resultado)
            print(f"OK ({resultado['tempo_total']:.4f}s)")
        else:
            print(f"ERRO: {resultado['erro']}")
        time.sleep(0.1)  # Pequena pausa entre envios
    
    print()
    
    # Resultados TLS
    print("-" * 60)
    print("Testando TLS...")
    print("-" * 60)
    
    resultados_tls = []
    for i in range(num_envios):
        print(f"  Envio {i+1}/{num_envios}...", end=" ")
        resultado = enviar_tls(caminho_arquivo)
        if resultado['sucesso']:
            resultados_tls.append(resultado)
            print(f"OK ({resultado['tempo_total']:.4f}s)")
        else:
            print(f"ERRO: {resultado['erro']}")
        time.sleep(0.1)
    
    print()
    
    # Análise estatística
    if resultados_tcp and resultados_tls:
        print("=" * 60)
        print("   RESULTADOS DA COMPARAÇÃO")
        print("=" * 60)
        print()
        
        # Estatísticas TCP
        tempos_tcp = [r['tempo_total'] for r in resultados_tcp]
        tempos_envio_tcp = [r['tempo_envio'] for r in resultados_tcp]
        
        # Estatísticas TLS
        tempos_tls = [r['tempo_total'] for r in resultados_tls]
        tempos_envio_tls = [r['tempo_envio'] for r in resultados_tls]
        tempos_handshake = [r['tempo_handshake'] for r in resultados_tls]
        
        print(f"{'Métrica':<35} {'TCP':>12} {'TLS':>12} {'Diferença':>12}")
        print("-" * 71)
        
        media_tcp = statistics.mean(tempos_tcp)
        media_tls = statistics.mean(tempos_tls)
        diferenca = ((media_tls - media_tcp) / media_tcp) * 100
        print(f"{'Tempo total médio (s)':<35} {media_tcp:>12.4f} {media_tls:>12.4f} {diferenca:>+11.1f}%")
        
        media_envio_tcp = statistics.mean(tempos_envio_tcp)
        media_envio_tls = statistics.mean(tempos_envio_tls)
        diferenca_envio = ((media_envio_tls - media_envio_tcp) / media_envio_tcp) * 100 if media_envio_tcp > 0 else 0
        print(f"{'Tempo de envio médio (s)':<35} {media_envio_tcp:>12.4f} {media_envio_tls:>12.4f} {diferenca_envio:>+11.1f}%")
        
        media_handshake = statistics.mean(tempos_handshake)
        print(f"{'Tempo de handshake TLS (s)':<35} {'N/A':>12} {media_handshake:>12.4f} {'-':>12}")
        
        if len(tempos_tcp) > 1:
            desvio_tcp = statistics.stdev(tempos_tcp)
            desvio_tls = statistics.stdev(tempos_tls)
            print(f"{'Desvio padrão (s)':<35} {desvio_tcp:>12.4f} {desvio_tls:>12.4f}")
        
        taxa_tcp = tamanho / media_envio_tcp / 1024 if media_envio_tcp > 0 else 0
        taxa_tls = tamanho / media_envio_tls / 1024 if media_envio_tls > 0 else 0
        print(f"{'Taxa média de transferência (KB/s)':<35} {taxa_tcp:>12.2f} {taxa_tls:>12.2f}")
        
        print()
        print("-" * 71)
        print()
        
        # Informações TLS
        if resultados_tls:
            print("Informações da conexão TLS:")
            print(f"  - Versão: {resultados_tls[0]['versao_tls']}")
            print(f"  - Cipher: {resultados_tls[0]['cipher'][0]}")
        
        print()
        print("=" * 60)
        print("   ANÁLISE DO OVERHEAD")
        print("=" * 60)
        print()
        
        overhead_tempo = media_tls - media_tcp
        overhead_percentual = (overhead_tempo / media_tcp) * 100 if media_tcp > 0 else 0
        
        print(f"Overhead de tempo absoluto: {overhead_tempo:.4f} segundos")
        print(f"Overhead de tempo relativo: {overhead_percentual:.1f}%")
        print(f"Tempo gasto apenas no handshake TLS: {media_handshake:.4f} segundos")
        print(f"Proporção do handshake no overhead: {(media_handshake/overhead_tempo)*100:.1f}%" if overhead_tempo > 0 else "N/A")
        
        print()
        print("Conclusões:")
        print("-" * 60)
        if overhead_percentual > 0:
            print(f"• O TLS adiciona um overhead de aproximadamente {overhead_percentual:.1f}%")
            print(f"• O handshake TLS é responsável por grande parte deste overhead")
            print(f"• Para transferências maiores, o overhead relativo tende a diminuir")
        print(f"• A segurança proporcionada pelo TLS justifica o overhead na maioria dos casos")
        
        # Salva relatório
        with open('relatorio_comparacao.txt', 'w', encoding='utf-8') as f:
            f.write("RELATÓRIO DE COMPARAÇÃO TCP vs TLS\n")
            f.write(f"Data: {datetime.now()}\n")
            f.write(f"Arquivo testado: {caminho_arquivo}\n")
            f.write(f"Tamanho: {tamanho} bytes\n")
            f.write(f"Número de envios: {num_envios}\n")
            f.write("\n")
            f.write(f"RESULTADOS:\n")
            f.write(f"- Tempo médio TCP: {media_tcp:.4f}s\n")
            f.write(f"- Tempo médio TLS: {media_tls:.4f}s\n")
            f.write(f"- Overhead: {overhead_percentual:.1f}%\n")
            f.write(f"- Tempo médio de handshake: {media_handshake:.4f}s\n")
            if resultados_tls:
                f.write(f"- Versão TLS: {resultados_tls[0]['versao_tls']}\n")
                f.write(f"- Cipher: {resultados_tls[0]['cipher'][0]}\n")
        
        print()
        print("[+] Relatório salvo em: relatorio_comparacao.txt")
    
    else:
        print("[-] Não foi possível completar a comparação.")
        print("[*] Certifique-se de que ambos os servidores estão rodando:")
        print("    - python servidor_tcp.py (porta 5000)")
        print("    - python servidor_tls.py (porta 5001)")


def main():
    """Função principal."""
    if len(sys.argv) < 2:
        caminho_arquivo = 'arquivo_teste.txt'
    else:
        caminho_arquivo = sys.argv[1]
    
    num_envios = 5
    if len(sys.argv) >= 3:
        try:
            num_envios = int(sys.argv[2])
        except ValueError:
            pass
    
    executar_comparacao(caminho_arquivo, num_envios)


if __name__ == '__main__':
    main()

