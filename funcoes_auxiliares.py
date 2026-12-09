import json
from pathlib import Path
from agencia import Agencia
from conta import ContaCorrente

# Define o caminho completo do arquivo JSON na mesma pasta onde este script está localizado
ARQUIVO_DADOS = Path(__file__).with_name("dados_bancarios.json")

# Cria e retorna uma agência padrão caso o arquivo de dados ainda não exista
def nova_agencia():
    return Agencia("001", "Agência Exemplo", "Endereço não informado")

# Comando geral em json para salvar as listas que serão feitas durante o código
def salvar_agencias(agencias):
    with ARQUIVO_DADOS.open("w", encoding="utf-8") as arquivo:
        json.dump([agencia.to_dict() for agencia in agencias], arquivo, indent=4, ensure_ascii=False)

# função feita com auxilio de intekigencia artificial
def carregar_agencias():
    # Se o arquivo ainda não existir, inicia o sistema com uma agência padrão
    if not ARQUIVO_DADOS.exists():
        return [nova_agencia()]

    with ARQUIVO_DADOS.open("r", encoding="utf-8") as arquivo:
        dados = json.load(arquivo)

    # Aceita tanto um único objeto de agência (dict) quanto uma lista de agências (list)
    if isinstance(dados, dict):
        registros = [dados]
    elif isinstance(dados, list):
        registros = dados
    else:
        raise ValueError("O arquivo de dados deve conter um objeto ou uma lista de agências.")

    # Garante que todos os elementos dentro da lista sejam dicionários válidos
    if not all(isinstance(registro, dict) for registro in registros):
        raise ValueError("Cada registro do arquivo de dados deve ser um objeto de agência.")

    # Reconstrói os objetos Agencia e verifica se existem números de agência duplicados
    agencias = [Agencia.from_dict(registro) for registro in registros]
    numeros = [agencia.numero for agencia in agencias]
    if len(numeros) != len(set(numeros)):
        raise ValueError("O arquivo de dados contém números de agência duplicados.")

    return agencias

#-----------------------------------------
#      FUNÇÕES DE BUSCA NO SISTEMA
# ----------------------------------------

def encontrar_agencia(agencias, numero):
    return next((agencia for agencia in agencias if agencia.numero == numero), None)


def encontrar_cliente(agencia, cpf):
    return next((cliente for cliente in agencia.clientes if cliente.cpf == cpf), None,)


def encontrar_conta(cliente, numero):
    return next((conta for conta in cliente.contas if conta.numero == numero), None,)


def encontrar_contas_com_chave_pix(agencias, chave):
    return [conta for agencia in agencias for cliente in agencia.clientes for conta in cliente.contas if isinstance(conta, ContaCorrente) and chave in conta.chaves_pix]

#----------------------------------------------
#    MÉTRICAS ADMINISTRATIVAS E VALIDAÇÕES
# ---------------------------------------------

def gerar_dashboard_admin(agencias):
    todos_clientes = []
    todas_contas = []

    # Percorre a hierarquia completa (Agência -> Cliente -> Conta) para reunir todos os registros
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

    # Filtra apenas as contas com saldo maior que zero e calcula os totalizadores
    contas_positivas = [item for item in todas_contas if item["conta"].saldo > 0]
    saldo_total = sum(item["conta"].saldo for item in todas_contas)
    total_contas = len(todas_contas)
    saldo_medio = saldo_total / total_contas if total_contas > 0 else 0.0

    # Identifica as contas com o maior e o menor saldo (evita erro se não houver nenhuma conta)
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

def validar_cpf(cpf: str) -> bool:
    # Mantém apenas os caracteres numéricos
    cpf_limpo = "".join(c for c in str(cpf) if c.isdigit())

    # Verifica se tem 11 dígitos e se não é uma sequência repetida (ex: 111.111.111-11)
    if len(cpf_limpo) != 11 or cpf_limpo == cpf_limpo[0] * 11:
        return False

    # Cálculo do 1º dígito verificador: multiplique os 9 primeiros dígitos pelos pesos 10, 9, 8, 7, 6, 5, 4, 3, 2 e some tudo. Pegue o resto da divisão dessa soma por 11. Se o resto for menor que 2, o dígito é 0; caso contrário, é 11 - resto.
    soma_1 = sum(int(cpf_limpo[i]) * (10 - i) for i in range(9))
    resto = soma_1 % 11
    if resto < 2:
        digito_1 = 0
    else:
        digito_1 = 11 - resto

    # Cálculo do 2º dígito verificador: multiplique os 9 primeiros dígitos junto com o 1º dígito encontrado pelos pesos 11, 10, 9, 8, 7, 6, 5, 4, 3, 2 e some tudo. Pegue o resto da divisão por 11: se for menor que 2, o dígito é 0; senão, é 11 - resto.
    soma_2 = sum(int(cpf_limpo[i]) * (11 - i) for i in range(10))
    resto_2 = soma_2 % 11
    if resto_2 < 2:
        digito_2 = 0
    else:
        digito_2 = 11 - resto_2

    return digito_1 == int(cpf_limpo[9]) and digito_2 == int(cpf_limpo[10])