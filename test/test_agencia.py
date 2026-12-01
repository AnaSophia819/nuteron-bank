from agencia import Agencia
from cliente import Cliente

# Os teses foramescritos com auxílio de inteligencia artificial para fins de cunsulta e aprimoramento do código, não são 100% gerados por IA, utilizei apenas para corrigir erros e dar um empurrao inicial na escrita dos testes, mas a lógica e a implementação foram feitas por mim, com base no código do projeto. Ass: Teógenis

def criar_agencia():
    """Cria uma agência com dados padrão para os testes"""
    return Agencia("1234", "Centro", "Rua Principal, 100")


def test_agencia_adicionar_cliente_sem_duplicar():
    """Verifica se adicionarCliente mantém cada cliente uma única vez"""
    agencia = criar_agencia()
    cliente = Cliente("Ana", "123", "9999", "ana@email.com")

    agencia.adicionar_cliente(cliente)
    agencia.adicionar_cliente(cliente)

    assert agencia.clientes == [cliente]


def test_agencia_obter_clientes():
    """Verifica se getCliente retorna a lista de clientes cadastrados"""
    agencia = criar_agencia()
    cliente = Cliente("Ana", "123", "9999", "ana@email.com")
    agencia.adicionar_cliente(cliente)

    assert agencia.get_clientes() == [cliente]


def test_agencia_serializar_e_deserializar_com_clientes():
    """Verifica se os dados da agência e seus clientes podem ser restaurados"""
    agencia = criar_agencia()
    agencia.adicionar_cliente(Cliente("Ana", "123", "9999", "ana@email.com"))

    agencia_restaurada = Agencia.from_dict(agencia.to_dict())

    assert agencia_restaurada.numero == "1234"
    assert agencia_restaurada.nome == "Centro"
    assert agencia_restaurada.endereco == "Rua Principal, 100"
    assert len(agencia_restaurada.clientes) == 1
    assert isinstance(agencia_restaurada.clientes[0], Cliente)
    assert agencia_restaurada.clientes[0].cpf == "123"

