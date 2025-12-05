"""
Script para gerar certificados autoassinados para teste TLS
Trabalho Prático: TCP vs TLS

Este script gera um certificado autoassinado e uma chave privada
para serem usados nos testes do servidor e cliente TLS.
"""

import subprocess
import os
import sys


def verificar_openssl():
    """Verifica se o OpenSSL está instalado."""
    try:
        resultado = subprocess.run(['openssl', 'version'], 
                                   capture_output=True, text=True)
        print(f"[+] OpenSSL encontrado: {resultado.stdout.strip()}")
        return True
    except FileNotFoundError:
        print("[-] OpenSSL não encontrado!")
        print("[*] Por favor, instale o OpenSSL ou use o método alternativo com Python")
        return False


def gerar_com_openssl():
    """Gera certificados usando OpenSSL."""
    print("[*] Gerando chave privada RSA de 2048 bits...")
    
    # Gera a chave privada
    subprocess.run([
        'openssl', 'genrsa',
        '-out', 'chave_privada.pem',
        '2048'
    ], check=True)
    
    print("[*] Gerando certificado autoassinado...")
    
    # Gera o certificado autoassinado
    subprocess.run([
        'openssl', 'req',
        '-new', '-x509',
        '-key', 'chave_privada.pem',
        '-out', 'certificado.pem',
        '-days', '365',
        '-subj', '/C=BR/ST=RJ/L=Rio de Janeiro/O=UFRJ/OU=Seguranca/CN=localhost'
    ], check=True)
    
    print("[+] Certificados gerados com sucesso!")
    return True


def gerar_com_python():
    """Gera certificados usando biblioteca cryptography do Python."""
    try:
        from cryptography import x509
        from cryptography.x509.oid import NameOID
        from cryptography.hazmat.primitives import hashes
        from cryptography.hazmat.primitives.asymmetric import rsa
        from cryptography.hazmat.primitives import serialization
        from datetime import datetime, timedelta
        
        print("[*] Gerando chave privada RSA de 2048 bits...")
        
        # Gera a chave privada
        chave_privada = rsa.generate_private_key(
            public_exponent=65537,
            key_size=2048,
        )
        
        print("[*] Gerando certificado autoassinado...")
        
        # Define os atributos do certificado
        subject = issuer = x509.Name([
            x509.NameAttribute(NameOID.COUNTRY_NAME, "BR"),
            x509.NameAttribute(NameOID.STATE_OR_PROVINCE_NAME, "RJ"),
            x509.NameAttribute(NameOID.LOCALITY_NAME, "Rio de Janeiro"),
            x509.NameAttribute(NameOID.ORGANIZATION_NAME, "UFRJ"),
            x509.NameAttribute(NameOID.ORGANIZATIONAL_UNIT_NAME, "Seguranca"),
            x509.NameAttribute(NameOID.COMMON_NAME, "localhost"),
        ])
        
        # Cria o certificado
        certificado = (
            x509.CertificateBuilder()
            .subject_name(subject)
            .issuer_name(issuer)
            .public_key(chave_privada.public_key())
            .serial_number(x509.random_serial_number())
            .not_valid_before(datetime.utcnow())
            .not_valid_after(datetime.utcnow() + timedelta(days=365))
            .add_extension(
                x509.SubjectAlternativeName([
                    x509.DNSName("localhost"),
                    x509.IPAddress(ipaddress.IPv4Address("127.0.0.1")),
                ]),
                critical=False,
            )
            .sign(chave_privada, hashes.SHA256())
        )
        
        # Salva a chave privada
        with open("chave_privada.pem", "wb") as f:
            f.write(chave_privada.private_bytes(
                encoding=serialization.Encoding.PEM,
                format=serialization.PrivateFormat.TraditionalOpenSSL,
                encryption_algorithm=serialization.NoEncryption()
            ))
        
        # Salva o certificado
        with open("certificado.pem", "wb") as f:
            f.write(certificado.public_bytes(serialization.Encoding.PEM))
        
        print("[+] Certificados gerados com sucesso!")
        return True
        
    except ImportError:
        print("[-] Biblioteca 'cryptography' não encontrada!")
        print("[*] Instale com: pip install cryptography")
        return False
    except Exception as e:
        print(f"[-] Erro ao gerar certificados: {e}")
        return False


def main():
    """Função principal."""
    print("=" * 50)
    print("   GERADOR DE CERTIFICADOS SSL/TLS")
    print("=" * 50)
    print()
    
    # Verifica se os certificados já existem
    if os.path.exists('certificado.pem') and os.path.exists('chave_privada.pem'):
        print("[*] Certificados já existem!")
        resposta = input("[?] Deseja gerar novos certificados? (s/n): ").lower()
        if resposta != 's':
            print("[*] Mantendo certificados existentes.")
            return
    
    print()
    
    # Tenta gerar com OpenSSL primeiro
    if verificar_openssl():
        print()
        try:
            gerar_com_openssl()
        except subprocess.CalledProcessError as e:
            print(f"[-] Erro ao executar OpenSSL: {e}")
            print("[*] Tentando método alternativo com Python...")
            import ipaddress  # Import necessário para o método Python
            gerar_com_python()
    else:
        print()
        print("[*] Tentando gerar com biblioteca Python...")
        import ipaddress  # Import necessário para o método Python
        gerar_com_python()
    
    print()
    print("-" * 50)
    print("[*] Arquivos gerados:")
    
    if os.path.exists('certificado.pem'):
        tamanho = os.path.getsize('certificado.pem')
        print(f"    - certificado.pem ({tamanho} bytes)")
    
    if os.path.exists('chave_privada.pem'):
        tamanho = os.path.getsize('chave_privada.pem')
        print(f"    - chave_privada.pem ({tamanho} bytes)")
    
    print()
    print("[!] IMPORTANTE: Estes certificados são apenas para TESTE!")
    print("[!] Em produção, use certificados de uma CA confiável.")
    print()
    print("[*] Agora você pode executar:")
    print("    1. python servidor_tls.py")
    print("    2. python cliente_tls.py arquivo_teste.txt")


if __name__ == '__main__':
    # Adiciona import necessário para o método Python
    try:
        import ipaddress
    except ImportError:
        pass
    
    main()

