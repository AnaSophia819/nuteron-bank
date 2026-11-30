import pytest

from conta import Conta, ContaCorrente, ContaPoupanca


def criar_conta_poupanca(saldo=100.0):
    """Cria uma conta poupança com dados padrão para os testes"""
    return ContaPoupanca(
        numero="001", 
        agencia="1234", 
        saldo=saldo
        )


def criar_conta_corrente(saldo=100.0):
    """Cria uma conta corrente com dados padrão para os testes"""
    return ContaCorrente(
        numero="002",
        agencia="1234",
        saldo=saldo,
        limite_cheque_especial=500.0,
        tarifa_mensal=10.0,
    )


def test_conta_poupanca_depositar():
    """Verifica se depositar aumenta o saldo e informa o sucesso"""
    conta = criar_conta_poupanca()

    resultado = conta.depositar("50")

    assert resultado == (True, "Depósito realizado com sucesso")
    assert conta.saldo == 150.0


def test_conta_poupanca_sacar_com_saldo_suficiente():
    """Verifica se sacar desconta o valor quando há saldo suficiente"""
    conta = criar_conta_poupanca()

    resultado = conta.sacar(40)

    assert resultado == (True, "Saque realizado com sucesso.")
    assert conta.saldo == 60.0


def test_conta_poupanca_sacar_com_saldo_insuficiente():
    """Verifica se sacar recusa o valor e preserva o saldo insuficiente"""
    conta = criar_conta_poupanca()

    resultado = conta.sacar(150)

    assert resultado == (False, "Saldo insuficiente. Informe um valor menor")
    assert conta.saldo == 100.0


def test_conta_poupanca_aplicar_rendimento():
    """Verifica se aplicar_rendimento acrescenta um por cento ao saldo"""
    conta = criar_conta_poupanca(saldo=1000.0)

    conta.aplicar_rendimento()

    assert conta.saldo == 1010.0


def test_conta_poupanca_consultar_projecao_rendimento():
    """Verifica a projeção composta sem alterar o saldo atual da conta"""
    conta = criar_conta_poupanca(saldo=1000.0)

    projecao = conta.consultar_projecao_rendimento(2)

    assert projecao == pytest.approx(1020.1)
    assert conta.saldo == 1000.0


def test_conta_poupanca_resgate_total():
    """Verifica se regaste_total retorna o saldo e zera a conta"""
    conta = criar_conta_poupanca(saldo=125.0)

    saldo_resgatado = conta.regaste_total()

    assert saldo_resgatado == 125.0
    assert conta.saldo == 0.0


def test_conta_poupanca_serializar_e_deserializar():
    """Verifica se os dados da poupança podem ser salvos e restaurados"""
    conta = criar_conta_poupanca(saldo=250.0)
    conta.taxa_rendimento = 0.02

    conta_restaurada = Conta.from_dict(conta.to_dict())

    assert isinstance(conta_restaurada, ContaPoupanca)
    assert conta_restaurada.numero == "001"
    assert conta_restaurada.agencia == "1234"
    assert conta_restaurada.saldo == 250.0
    assert conta_restaurada.taxa_rendimento == 0.02


def test_conta_corrente_depositar():
    """Verifica se depositar aumenta o saldo da conta corrente"""
    conta = criar_conta_corrente()

    resultado = conta.depositar("25")

    assert resultado == (True, "Depósito realizado com sucesso.")
    assert conta.saldo == 125.0


def test_conta_corrente_sacar_com_saldo_suficiente():
    """Verifica se sacar desconta o valor disponível da conta corrente"""
    conta = criar_conta_corrente()

    resultado = conta.sacar(30)

    assert resultado is True
    assert conta.saldo == 70.0


def test_conta_corrente_sacar_com_saldo_insuficiente():
    """Verifica se sacar recusa o valor e mantém o saldo da conta"""
    conta = criar_conta_corrente()

    resultado = conta.sacar(150)

    assert resultado is False
    assert conta.saldo == 100.0


def test_conta_corrente_cobrar_tarifa_com_saldo_suficiente():
    """Verifica se cobrar_tarifa_mensal desconta a tarifa configurada"""
    conta = criar_conta_corrente(saldo=100.0)

    resultado = conta.cobrar_tarifa_mensal()

    assert resultado is True
    assert conta.saldo == 90.0


def test_conta_corrente_cobrar_tarifa_com_saldo_insuficiente():
    """Verifica se a cobrança da tarifa falha sem alterar o saldo"""
    conta = criar_conta_corrente(saldo=5.0)

    resultado = conta.cobrar_tarifa_mensal()

    assert resultado == (
        False,
        "Saldo insuficiente para cobrar a tarifa mensal.",
    )
    assert conta.saldo == 5.0


def test_conta_corrente_cadastrar_chave_pix():
    """Verifica o cadastro de uma chave PIX e a recusa de duplicatas"""
    conta = criar_conta_corrente()

    primeiro_cadastro = conta.cadastrar_chave_pix("ana@email.com")
    cadastro_duplicado = conta.cadastrar_chave_pix("ana@email.com")

    assert primeiro_cadastro == (True, "Chave PIX cadastrada com sucesso.")
    assert cadastro_duplicado == (False, "Chave PIX já cadastrada.")
    assert conta.chaves_pix == ["ana@email.com"]


def test_conta_corrente_serializar_e_deserializar():
    """Verifica se os dados da conta corrente podem ser restaurados na conversão de json para objeto"""
    conta = criar_conta_corrente(saldo=200.0)
    conta.cadastrar_chave_pix("ana@email.com")

    conta_restaurada = Conta.from_dict(conta.to_dict())

    assert isinstance(conta_restaurada, ContaCorrente)
    assert conta_restaurada.numero == "002"
    assert conta_restaurada.agencia == "1234"
    assert conta_restaurada.saldo == 200.0
    assert conta_restaurada.limite_cheque_especial == 500.0
    assert conta_restaurada.tarifa_mensal == 10.0
    assert conta_restaurada.chaves_pix == ["ana@email.com"]


def test_conta_deserializar_tipo_desconhecido():
    """Verifica se tipo de conta inválido gera ValueError explicativo"""
    dados = {
        "tipo": "ContaInvestimento",
        "numero": "999",
        "agencia": "0001",
        "saldo": 0.0,
    }

    with pytest.raises(ValueError, match="Tipo de conta inválido no JSON"):
        Conta.from_dict(dados)
