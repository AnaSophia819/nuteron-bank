from cliente import Cliente
from conta import ContaPoupanca


def criar_cliente():
    """Cria um cliente com dados padrão para os testes."""
    return Cliente("Ana", "123", "9999", "ana@email.com")


def test_cliente_atualizar_cadastro():
    """Verifica se atualizarcadastro substitui todos os dados do cliente"""
    cliente = criar_cliente()

    cliente.atualizarcadastro(
        "Ana Silva",
        "456",
        "8888",
        "ana.silva@email.com",
    )

    assert cliente.nome == "Ana Silva"
    assert cliente.cpf == "456"
    assert cliente.telefone == "8888"
    assert cliente.email == "ana.silva@email.com"


def test_cliente_adicionar_conta_sem_duplicar():
    """Verifica se adicionarconta guarda a conta uma única vez"""
    cliente = criar_cliente()
    conta = ContaPoupanca("001", "1234", 100.0)

    cliente.adicionar_conta(conta)
    cliente.adicionar_conta(conta)

    assert cliente.contas_cliente == [conta]


def test_cliente_remover_conta_existente():
    """Verifica se remiover_onta remove uma conta já cadastrada"""
    cliente = criar_cliente()
    conta = ContaPoupanca("001", "1234", 100.0)
    cliente.adicionar_conta(conta)

    cliente.remover_conta(conta)

    assert cliente.contas_cliente == []


def test_cliente_remover_conta_inexistente():
    """Verifica se tentar remover conta ausente não altera a lista"""
    cliente = criar_cliente()
    conta = ContaPoupanca("001", "1234", 100.0)

    cliente.remover_conta(conta)

    assert cliente.contas_cliente == []


def test_cliente_obter_contas():
    """Verifica se get_contas retorna a lista cadastrada do cliente"""
    cliente = criar_cliente()
    conta = ContaPoupanca("001", "1234", 100.0)
    cliente.adicionar_conta(conta)

    assert cliente.get_contas() == [conta]


def test_cliente_serializar_e_deserializar_com_contas():
    """Verifica se o cliente e suas contas podem ser restaurados"""
    cliente = criar_cliente()
    cliente.adicionar_conta(ContaPoupanca("001", "1234", 100.0))

    cliente_restaurado = Cliente.from_dict(cliente.to_dict())

    assert cliente_restaurado.nome == "Ana"
    assert cliente_restaurado.cpf == "123"
    assert cliente_restaurado.telefone == "9999"
    assert cliente_restaurado.email == "ana@email.com"
    assert len(cliente_restaurado.contas_cliente) == 1
    assert isinstance(cliente_restaurado.contas_cliente[0], ContaPoupanca)
