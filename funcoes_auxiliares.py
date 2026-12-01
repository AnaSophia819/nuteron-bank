import json
from pathlib import Path
from agencia import Agencia
from cliente import Cliente

ARQUIVO_DADOS = Path(__file__).with_name("dados_bancarios.json")

def nova_agencia():
    return Agencia("001", "Agência Exemplo", "Endereço não informado")

# Comando geral em json para salvar as listas que serão feitas durante o código
def salvar_agencia(agencia):
    with ARQUIVO_DADOS.open("w") as arquivo:
        json.dump(agencia.to_dict(), arquivo, indent=4, ensure_ascii=False)

# Comando geral em json para carregar as listas durante o código
def carregar_agencia():
    if not ARQUIVO_DADOS.exists():
        return nova_agencia()

    with ARQUIVO_DADOS.open("r") as arquivo:
        dados = json.load(arquivo)

    if not isinstance(dados, dict):
        raise ValueError("O arquivo de dados deve conter um objeto JSON de agência.")

    agencia = Agencia(
        numero=dados["numero"],
        nome=dados["nome"],
        endereco=dados["endereco"],
    )
    for dados_cliente in dados.get("clientes", []):
        agencia.adicionarCliente(Cliente.from_dict(dados_cliente))

    return agencia


def encontrar_cliente(agencia, cpf):
    return next((cliente for cliente in agencia.clientes if cliente.cpf == cpf), None,)


def encontrar_conta(cliente, numero):
    return next((conta for conta in cliente.contas_cliente if conta.numero == numero), None,)

