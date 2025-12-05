import socket
import ssl
import threading
import os
import subprocess
from abc import ABC, abstractmethod

class ConnectServer(ABC):

    @abstractmethod
    def createSocket(self):
        pass
    @abstractmethod
    def runClient(self, client_socket: socket.socket, client_address):
        pass

    @abstractmethod
    def runServer(self):
        pass

    @abstractmethod
    def close(self):
        pass

class TCPConnectServer(ConnectServer):
    def __init__(self, nome, server_ip, port):
        self.server_ip = server_ip
        self.port = port
        self.nome = nome

        self.clients = []
        self.server = None

    def runClient(self, client_socket: socket.socket, client_address):

        print(f"{client_address}::Cliente acessando {self.nome}")
        try:
            while True:
                data = client_socket.recv(1024)
                if not data:
                    break  # cliente fechou

                # O que o servidor vai executar ...
                # Como apenas queremos que o cliente envie arquivos texto, não fará nada
                
                

        finally:
            print(f"{client_address}::Cliente desconectado de {self.nome}")
            client_socket.close()

    def createSocket(self):
        # Cria um socket TCP para servidor e faz o bind com o ip e porta
        self.server = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        self.server.bind((self.server_ip, self.port))

        self.server.listen(5)
        print(f"{self.nome}::Escutando em {self.server_ip}:{self.port}")

    def runServer(self):
        
        while True:
            try:
                client_socket, client_address = self.server.accept()
                self.clients.append((client_socket, client_address))

                # cria uma thread por cliente
                t = threading.Thread(
                    target=self.runClient,
                    args=(client_socket, client_address),
                    daemon=True,  # encerra junto com o processo
                )
                t.start()
            except OSError:
                break

    def close(self):
        if self.server:
            self.server.close()
        print(f"{self.nome}::Servidor encerrado.")

class TLSConnectServer(TCPConnectServer):
    CERT_PATH = os.path.join("tls", "cert.pem")
    KEY_PATH = os.path.join("tls", "key.pem")

    def __init__(self,  nome, server_ip, port):
        super().__init__(nome, server_ip, port)

        self.context = None
        self.sockNormal = None

    def generateKeys(self, bits=2048, days=10):

        # Se já existem os dois arquivos, não gera de novo.
        if os.path.exists(self.CERT_PATH) and os.path.exists(self.KEY_PATH):
            print(f"{self.nome}::Chaves TLS já existem.")
            return

        os.makedirs(os.path.dirname(self.CERT_PATH), exist_ok=True) # Cria a pasta tls
        print(f"{self.nome}::Gerando certificado RSA {bits} bits...")

        # Gera chave e certificado autoassinado
        subprocess.run([
            "openssl", "req",
            "-newkey", f"rsa:{bits}",
            "-nodes",
            "-keyout", self.KEY_PATH,
            "-x509",
            "-days", str(days),
            "-out", self.CERT_PATH,
            "-subj", f"/CN={self.server_ip}",
        ], check=True)
        print(f"{self.nome}::Certificado TLS gerado com sucesso em {self.CERT_PATH}")

    def createSocket(self):

        self.generateKeys() # Cria chave e certificado caso não exista

        # contexto TLS
        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.context.load_cert_chain(self.CERT_PATH, self.KEY_PATH)

        super().createSocket()

    def runServer(self):
        while True:
            try:
                client_socket, client_address = self.server.accept()

                # Wrap de tls sobre o tcp
                tls_client_socket = self.context.wrap_socket(
                    client_socket,
                    server_side=True
                ) 

                self.clients.append((tls_client_socket, client_address))

                # cria uma thread por cliente
                t = threading.Thread(
                    target=self.runClient,
                    args=(tls_client_socket, client_address),
                    daemon=True,  # encerra junto com o processo
                )
                t.start()

            except Exception:
                break


class TCPClient:
    def __init__(self, server_ip, server_port):
        self.server_ip = server_ip
        self.server_port = server_port

        self.socket = None

    def getServerName(self):
        return f"{self.server_ip}:{self.server_port}"
    def getName(self):
        if self.socket == None:
            return
        self.local_ip, self.local_port = self.socket.getsockname()
        return f"{self.local_ip}:{self.local_port}"

    def connect(self, printSuccess:bool=True):
        self.socket = socket.create_connection((self.server_ip, self.server_port))
        if printSuccess:
            print(f"{self.getName()}::Conectado via TCP a {self.getServerName()}")
    
    def send(self, data):
        if self.socket == None:
            return
        self.socket.sendall(data)

    def recv(self, tam=1024):
        if self.socket == None:
            return
        return self.socket.recv(tam)

    def close(self):
        if self.socket is None:
            return
        try:
            self.socket.shutdown(socket.SHUT_RDWR)
        except OSError:
            pass
        self.socket.close()
        self.socket = None


class TLSClient(TCPClient):
    CERT_PATH = os.path.join("tls", "cert.pem")

    def __init__(self, server_ip, server_port):
        super().__init__(server_ip, server_port)

        self.context = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT)
        self.context.load_verify_locations(self.CERT_PATH)


        ## verificar
        self.context.verify_mode = ssl.CERT_REQUIRED
        self.context.check_hostname = True

        self.normal_socket = None



    def connect(self, printSuccess:bool=True):
        super().connect(False)
        self.normal_socket = self.socket
        
        # Encapsula o socket com o header TLS
        self.socket = self.context.wrap_socket(
            self.normal_socket, 
            server_hostname=self.server_ip
            )
        if printSuccess:
            print(f"{self.getName()}::Conectado via TLS a {self.getServerName()}")


__all__ = [
    "TCPConnectServer",
    "TLSConnectServer",
    "TCPClient",
    "TLSClient",
]