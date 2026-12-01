from datetime import date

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

    assert resultado is None
    assert conta.saldo == 150.0
    assert conta.transacoes == [{"tipo": "DEPOSITO", "valor": 50.0, "data": date.today().isoformat()}]


def test_conta_poupanca_sacar_com_saldo_suficiente():
    """Verifica se sacar desconta o valor quando há saldo suficiente"""
    conta = criar_conta_poupanca()

    resultado = conta.sacar(40)

    assert resultado is True
    assert conta.saldo == 60.0
    assert conta.transacoes[-1]["tipo"] == "SAQUE"
    assert conta.transacoes[-1]["valor"] == 40.0


def test_conta_poupanca_sacar_com_saldo_insuficiente():
    """Verifica se sacar recusa o valor e preserva o saldo insuficiente"""
    conta = criar_conta_poupanca()

    resultado = conta.sacar(150)

    assert resultado is False
    assert conta.saldo == 100.0
    assert conta.transacoes == []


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

    saldo_resgatado = conta.resgate_total()

    assert saldo_resgatado == 125.0
    assert conta.saldo == 0.0
    assert conta.transacoes[-1]["tipo"] == "SAQUE"
    assert conta.transacoes[-1]["valor"] == 125.0


def test_conta_poupanca_serializar_e_deserializar():
    """Verifica se os dados da poupança podem ser salvos e restaurados"""
    conta = criar_conta_poupanca(saldo=250.0)
    conta.taxa_rendimento = 0.02
    conta.transacoes = [{"tipo": "DEPOSITO", "valor": 250.0, "data": date.today().isoformat()}]

    conta_restaurada = Conta.from_dict(conta.to_dict())

    assert isinstance(conta_restaurada, ContaPoupanca)
    assert conta_restaurada.numero == "001"
    assert conta_restaurada.agencia == "1234"
    assert conta_restaurada.saldo == 250.0
    assert conta_restaurada.taxa_rendimento == 0.02
    assert conta_restaurada.transacoes == conta.transacoes
    assert not hasattr(conta_restaurada, "chaves_pix")


def test_conta_corrente_depositar():
    """Verifica se depositar aumenta o saldo da conta corrente"""
    conta = criar_conta_corrente()

    resultado = conta.depositar("25")

    assert resultado is None
    assert conta.saldo == 125.0
    assert conta.transacoes[-1]["tipo"] == "DEPOSITO"
    assert conta.transacoes[-1]["valor"] == 25.0


def test_conta_corrente_sacar_com_saldo_suficiente():
    """Verifica se sacar desconta o valor disponível da conta corrente"""
    conta = criar_conta_corrente()

    resultado = conta.sacar(30)

    assert resultado is True
    assert conta.saldo == 70.0
    assert conta.transacoes[-1]["tipo"] == "SAQUE"
    assert conta.transacoes[-1]["valor"] == 30.0


def test_conta_corrente_sacar_com_saldo_insuficiente():
    """Verifica se sacar recusa o valor e mantém o saldo da conta"""
    conta = criar_conta_corrente()

    resultado = conta.sacar(650)

    assert resultado is False
    assert conta.saldo == 100.0
    assert conta.transacoes == []


def test_conta_corrente_sacar_ate_o_limite_do_cheque_especial():
    """Permite sacar saldo mais o limite, deixando a conta no limite negativo."""
    conta = criar_conta_corrente()

    resultado = conta.sacar(600)

    assert resultado is True
    assert conta.saldo == -500.0
    assert conta.transacoes[-1]["tipo"] == "SAQUE"
    assert conta.transacoes[-1]["valor"] == 600.0


def test_conta_corrente_cobrar_tarifa_com_saldo_suficiente():
    """Verifica se cobrar_tarifa_mensal desconta a tarifa configurada"""
    conta = criar_conta_corrente(saldo=100.0)

    resultado = conta.cobrar_tarifa_mensal()

    assert resultado is True
    assert conta.saldo == 90.0
    assert conta.transacoes[-1]["tipo"] == "PAGAMENTO"
    assert conta.transacoes[-1]["valor"] == 10.0


def test_conta_corrente_cobrar_tarifa_com_saldo_insuficiente():
    """Verifica se a cobrança da tarifa falha sem alterar o saldo"""
    conta = criar_conta_corrente(saldo=5.0)

    resultado = conta.cobrar_tarifa_mensal()

    assert resultado == (False)
    assert conta.saldo == 5.0
    assert conta.transacoes == []


def test_conta_corrente_cadastrar_chave_pix():
    """Verifica o cadastro de uma chave PIX e a recusa de duplicatas"""
    conta = criar_conta_corrente()

    primeiro_cadastro = conta.cadastrar_chave_pix("ana@email.com")
    cadastro_duplicado = conta.cadastrar_chave_pix("ana@email.com")

    assert primeiro_cadastro == (True)
    assert cadastro_duplicado == (False)
    assert conta.chaves_pix == ["ana@email.com"]


def test_conta_corrente_cadastrar_chave_pix_e_preservar_ao_serializar():
    """Verifica cadastro de chave PIX em conta corrente e sua persistência no JSON."""
    conta = criar_conta_corrente()

    resultado = conta.cadastrar_chave_pix("ana@email.com")
    conta_restaurada = Conta.from_dict(conta.to_dict())

    assert resultado == (True)
    assert conta_restaurada.chaves_pix == ["ana@email.com"]


def test_conta_corrente_serializar_e_deserializar():
    """Verifica se os dados da conta corrente podem ser restaurados na conversão de json para objeto"""
    conta = criar_conta_corrente(saldo=200.0)
    conta.cadastrar_chave_pix("ana@email.com")
    conta.registrar_transacao("PIX_ENVIADO", 20.0)

    conta_restaurada = Conta.from_dict(conta.to_dict())

    assert isinstance(conta_restaurada, ContaCorrente)
    assert conta_restaurada.numero == "002"
    assert conta_restaurada.agencia == "1234"
    assert conta_restaurada.saldo == 200.0
    assert conta_restaurada.limite_cheque_especial == 500.0
    assert conta_restaurada.tarifa_mensal == 10.0
    assert conta_restaurada.chaves_pix == ["ana@email.com"]
    assert conta_restaurada.transacoes == [
        {
            "tipo": "PIX_ENVIADO",
            "valor": 20.0,
            "data": date.today().isoformat(),
        }
    ]


@pytest.mark.parametrize("criar_conta", [criar_conta_poupanca, criar_conta_corrente])
def test_depositar_valor_nao_positivo_nao_altera_saldo_ou_historico(criar_conta):
    """Recusa depósitos inválidos sem alterar saldo ou histórico."""
    conta = criar_conta()

    with pytest.raises(ValueError, match="maior que zero"):
        conta.depositar(0)

    assert conta.saldo == 100.0
    assert conta.transacoes == []


def test_transferir_pix_debita_credita_e_registra_nas_duas_contas():
    """Registra o envio e o recebimento com o mesmo valor e data."""
    conta_origem = criar_conta_corrente(saldo=100.0)
    conta_destino = ContaCorrente("003", "1234", 25.0, 500.0, 10.0)

    resultado = conta_origem.transferir_pix(conta_destino, 30.0)

    assert resultado is True
    assert conta_origem.saldo == 70.0
    assert conta_destino.saldo == 55.0
    assert conta_origem.transacoes[-1] == {
        "tipo": "PIX_ENVIADO",
        "valor": 30.0,
        "data": date.today().isoformat(),
    }
    assert conta_destino.transacoes[-1] == {
        "tipo": "PIX_RECEBIDO",
        "valor": 30.0,
        "data": date.today().isoformat(),
    }


def test_transferir_pix_sem_saldo_nao_altera_contas_ou_historico():
    """Recusa transferência sem saldo e não registra movimentação."""
    conta_origem = criar_conta_corrente(saldo=10.0)
    conta_destino = ContaCorrente("003", "1234", 25.0, 500.0, 10.0)

    resultado = conta_origem.transferir_pix(conta_destino, 30.0)

    assert resultado is False
    assert conta_origem.saldo == 10.0
    assert conta_destino.saldo == 25.0
    assert conta_origem.transacoes == []
    assert conta_destino.transacoes == []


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
