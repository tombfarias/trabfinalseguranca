from sockets import *
import threading

# Constantes
server_ip = "127.0.0.1"
port = 8000


# Servidor TCP
servidorTCP = TCPConnectServer()
servidorTCP.createSocket()

threading.Thread(target=servidorTCP.runServer, daemon=True).start()

# Cliente TCP
clienteTCP = TCPClient(server_ip, port)
clienteTCP.connect()

clienteTCP.send(arquivo)