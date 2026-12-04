import json
from pathlib import Path
from agencia import Agencia
from conta import ContaCorrente

ARQUIVO_DADOS = Path(__file__).with_name("dados_bancarios.json")

def nova_agencia():
    return Agencia("001", "Agência Exemplo", "Endereço não informado")

# Comando geral em json para salvar as listas que serão feitas durante o código
def salvar_agencias(agencias):
    with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
        json.dump([agencia.to_dict() for agencia in agencias], arquivo, indent=4, ensure_ascii=False)

# função feita com auxilio de intekigencia artificial
def carregar_agencias():
    if not ARQUIVO_DADOS.exists():
        return [nova_agencia()]

    with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    if isinstance(dados, dict):
        registros = [dados]
    elif isinstance(dados, list):
        registros = dados
    else:
        raise ValueError("O arquivo de dados deve conter um objeto ou uma lista de agências.")

    if not all(isinstance(registro, dict) for registro in registros):
        raise ValueError("Cada registro do arquivo de dados deve ser um objeto de agência.")

    agencias = [Agencia.from_dict(registro) for registro in registros]
    numeros = [agencia.numero for agencia in agencias]
    if len(numeros) != len(set(numeros)):
        raise ValueError("O arquivo de dados contém números de agência duplicados.")

    return agencias


def encontrar_agencia(agencias, numero):
    return next((agencia for agencia in agencias if agencia.numero == numero), None)


def encontrar_cliente(agencia, cpf):
    return next((cliente for cliente in agencia.clientes if cliente.cpf == cpf), None,)


def encontrar_conta(cliente, numero):
    return next((conta for conta in cliente.contas if conta.numero == numero), None,)


def encontrar_contas_com_chave_pix(agencias, chave):
    return [conta for agencia in agencias for cliente in agencia.clientes for conta in cliente.contas if isinstance(conta, ContaCorrente) and chave in conta.chaves_pix]

def gerar_dashboard_admin(agencias):
    todos_clientes = []
    todas_contas = []

    for agencia in agencias:
        for cliente in agencia.clientes:
            todos_clientes.append({
                "cliente": cliente,
                "agencia": agencia,
            })
            for conta in cliente.contas:
                todas_contas.append({
                    "conta": conta,
                    "cliente": cliente,
                    "agencia": agencia,
                    "tipo": "Poupança" if hasattr(conta, "taxa_rendimento") else "Corrente",
                })

    contas_positivas = [item for item in todas_contas if item["conta"].saldo > 0]
    saldo_total = sum(item["conta"].saldo for item in todas_contas)
    total_contas = len(todas_contas)
    saldo_medio = saldo_total / total_contas if total_contas > 0 else 0.0

    maior_item = max(todas_contas, key=lambda item: item["conta"].saldo) if todas_contas else None
    menor_item = min(todas_contas, key=lambda item: item["conta"].saldo) if todas_contas else None

    return {
        "total_clientes": len(todos_clientes),
        "total_contas": total_contas,
        "saldo_total": saldo_total,
        "saldo_medio": saldo_medio,
        "maior_saldo": maior_item["conta"].saldo if maior_item else 0.0,
        "maior_item": maior_item,
        "menor_saldo": menor_item["conta"].saldo if menor_item else 0.0,
        "menor_item": menor_item,
        "todos_clientes": todos_clientes,
        "contas_positivas": contas_positivas,
    }