# Trabalho Prático: TCP vs TLS

**Disciplina:** Segurança da Informação  
**Instituição:** UFRJ  
**Professor:** Gabriel Rodrigues Caldas de Aquino

## Objetivo

Implementação de cliente e servidor Python para envio de arquivos de texto utilizando:
1. Conexão TCP sem criptografia (texto plano)
2. Conexão TCP com TLS (transmissão segura)

## Estrutura dos Arquivos

```
├── servidor_tcp.py       # Servidor sem TLS (porta 5000)
├── servidor_tls.py       # Servidor com TLS (porta 5001)
├── cliente_tcp.py        # Cliente sem TLS
├── cliente_tls.py        # Cliente com TLS
├── gerar_certificados.py # Script para gerar certificados SSL
├── comparar_metodos.py   # Script de comparação automática
├── arquivo_teste.txt     # Arquivo de exemplo para testes
└── README.md             # Este arquivo
```

## Requisitos

- Python 3.7+
- OpenSSL (opcional, para geração de certificados)
- Biblioteca `cryptography` (alternativa ao OpenSSL)

```bash
pip install cryptography
```

## Instruções de Uso

### 1. Gerar os Certificados SSL

Antes de usar o modo TLS, é necessário gerar os certificados:

```bash
python gerar_certificados.py
```

Isso criará:
- `certificado.pem` - Certificado público
- `chave_privada.pem` - Chave privada

### 2. Modo TCP (Sem TLS)

**Terminal 1 - Iniciar o servidor:**
```bash
python servidor_tcp.py
```

**Terminal 2 - Enviar arquivo:**
```bash
python cliente_tcp.py arquivo_teste.txt
```

### 3. Modo TLS (Com Criptografia)

**Terminal 1 - Iniciar o servidor:**
```bash
python servidor_tls.py
```

**Terminal 2 - Enviar arquivo:**
```bash
python cliente_tls.py arquivo_teste.txt
```

### 4. Comparação Automática

Para comparar automaticamente ambos os métodos, inicie ambos os servidores e execute:

```bash
# Terminal 1
python servidor_tcp.py

# Terminal 2
python servidor_tls.py

# Terminal 3 - Comparação
python comparar_metodos.py arquivo_teste.txt 5
```

O último parâmetro (5) é o número de envios para cada método.

## Captura de Pacotes com Wireshark

### Configuração do Wireshark

1. Abra o Wireshark
2. Selecione a interface "Loopback" ou "Adapter for loopback traffic capture"
3. Aplique o filtro: `tcp.port == 5000 or tcp.port == 5001`

### O que Observar

**Sem TLS (porta 5000):**
- Os dados são visíveis em texto plano
- Use "Follow TCP Stream" para ver o conteúdo completo
- Você verá todas as informações do arquivo (senhas, dados pessoais, etc.)

**Com TLS (porta 5001):**
- O handshake TLS é visível (Client Hello, Server Hello, etc.)
- Os dados da aplicação aparecem criptografados
- Não é possível ler o conteúdo do arquivo

### Filtros Úteis do Wireshark

```
# Ver apenas TCP sem TLS
tcp.port == 5000

# Ver apenas TLS
tcp.port == 5001

# Ver handshake TLS
ssl.handshake

# Ver dados da aplicação TLS
ssl.app_data
```

## Análise do Overhead do TLS

O script `comparar_metodos.py` gera um relatório automático com:

- Tempo médio de conexão
- Tempo de handshake TLS
- Tempo de transferência
- Taxa de transferência (KB/s)
- Overhead percentual

### Fatores que Contribuem para o Overhead:

1. **Handshake TLS:**
   - Troca de certificados
   - Negociação de cipher suite
   - Geração de chaves de sessão

2. **Criptografia dos Dados:**
   - CPU adicional para cifrar/decifrar
   - Possível aumento no tamanho dos pacotes (padding)

3. **Verificação de Integridade:**
   - Cálculo de MAC (Message Authentication Code)

## Configurações de Porta

| Modo | Porta |
|------|-------|
| TCP  | 5000  |
| TLS  | 5001  |

## Logs

Os servidores geram logs de cada transferência:
- `log_tcp.txt` - Transferências sem TLS
- `log_tls.txt` - Transferências com TLS
- `relatorio_comparacao.txt` - Relatório de comparação

## Arquivos Recebidos

Os arquivos são salvos em:
- `arquivos_recebidos_tcp/` - Arquivos via TCP
- `arquivos_recebidos_tls/` - Arquivos via TLS

## Notas de Segurança

⚠️ **IMPORTANTE:**
- Os certificados gerados são **autoassinados** e apenas para **testes**
- Em produção, use certificados de uma **Autoridade Certificadora (CA)** confiável
- A opção `check_hostname = False` é usada apenas para testes locais

## Troubleshooting

### "Certificados não encontrados"
```bash
python gerar_certificados.py
```

### "Conexão recusada"
Verifique se o servidor está rodando na porta correta.

### Erro de SSL
Certifique-se de que os certificados foram gerados corretamente e estão no mesmo diretório.

## Referências

- [Documentação Python SSL](https://docs.python.org/3/library/ssl.html)
- [RFC 5246 - TLS 1.2](https://tools.ietf.org/html/rfc5246)
- [Wireshark TLS Decryption](https://wiki.wireshark.org/TLS)

