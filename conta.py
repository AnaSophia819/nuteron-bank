from abc import ABC, abstractmethod 
from datetime import date #importa a classe date do módulo datetime para lidar com datas

class Conta(ABC):
    
    def __init__(self, numero, agencia, saldo):
        self.numero = numero
        self.saldo = saldo
        self.agencia = agencia
        self.transacoes = []

    @abstractmethod
    def depositar(self, valor):
        pass

    @abstractmethod
    def sacar(self, valor):
        pass

    def registrar_transacao(self, tipo, valor, data_transacao=None):
        tipo = tipo.strip().upper()
        valor = float(valor)
        tipos_validos = {
            "SAQUE",
            "DEPOSITO",
            "PAGAMENTO",
            "PIX_RECEBIDO",
            "PIX_ENVIADO",
        }
        if tipo not in tipos_validos:
            raise ValueError(f"Tipo de transação inválido: {tipo}")
        if valor <= 0:
            raise ValueError("O valor da transação deve ser maior que zero.")

        self.transacoes.append({
            "tipo": tipo,
            "valor": valor,
            "data": data_transacao or date.today().isoformat(),
        })

    
    def transferir_pix(self, conta_destino, valor):
        if not isinstance(conta_destino, Conta):
            raise TypeError("A conta de destino deve ser uma conta bancária.")
        if conta_destino is self:
            raise ValueError("Não é possível transferir PIX para a mesma conta.")

        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do PIX deve ser maior que zero.")
        if self.saldo < valor:
            return False

        data_transacao = date.today().isoformat()
        self.saldo -= valor
        conta_destino.saldo += valor
        self.registrar_transacao("PIX_ENVIADO", valor, data_transacao)
        conta_destino.registrar_transacao("PIX_RECEBIDO", valor, data_transacao)
        return True

    # --- INTEGRAÇÃO COM JSON ---

    def to_dict(self):
        """Converte o objeto Conta para um dicionário (para salvar no JSON)"""
        return {
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": self.agencia,
        }
    
    @classmethod
    def from_dict(cls, dados):
        tipo = dados.get("tipo")
        
        campos_comuns = {
            "numero": dados["numero"],
            "agencia": dados["agencia"],
            "saldo": dados["saldo"],
        }

        if tipo == "ContaPoupanca":
            conta = ContaPoupanca(**campos_comuns)
            conta.taxa_rendimento = dados["taxaRendimento"]
        elif tipo == "ContaCorrente":
            conta = ContaCorrente(
                **campos_comuns,
                limite_cheque_especial=dados["limiteChequeEspecial"],
                tarifa_mensal=dados["tarifaMensal"],
            )
        else:
            raise ValueError(f"Tipo de conta inválido no JSON: {tipo!r}")

        if isinstance(conta, ContaCorrente):
            conta.chaves_pix = dados.get("chavesPix", [])
        conta.transacoes = [
            {**transacao, "tipo": transacao["tipo"].strip().upper()}
            for transacao in dados.get("transacoes", [])
        ]
        return conta


class ContaPoupanca(Conta):
    def __init__(self, numero, agencia, saldo):
        super().__init__(numero, agencia, saldo) 
        self.taxa_rendimento = 0.01 

    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self.saldo += valor
        self.registrar_transacao("DEPOSITO", valor)

    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        if self.saldo < valor:
            return False

        self.saldo -= valor
        self.registrar_transacao("SAQUE", valor)
        return True

    def aplicar_rendimento(self):
        rendimento = self.saldo * self.taxa_rendimento
        self.saldo += rendimento

    def consultar_projecao_rendimento(self, meses):
        saldo_projetado = self.saldo
        for _ in range(meses):
            saldo_projetado += saldo_projetado * self.taxa_rendimento
        return saldo_projetado

    def resgate_total(self):
        saldo_resgatado = self.saldo
        self.saldo = 0.0
        if saldo_resgatado > 0:
            self.registrar_transacao("SAQUE", saldo_resgatado)
        return saldo_resgatado

    def to_dict(self):
        return {
            "tipo": "ContaPoupanca",
            **super().to_dict(),
            "taxaRendimento": self.taxa_rendimento,
            "transacoes": self.transacoes,
        }
        
    
class ContaCorrente(Conta):
    def __init__(self, numero, agencia, saldo, limite_cheque_especial, tarifa_mensal):
        super().__init__(numero, agencia, saldo)
        self.limite_cheque_especial = limite_cheque_especial
        self.tarifa_mensal = tarifa_mensal
        self.chaves_pix = []

    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self.saldo += valor

        self.registrar_transacao("DEPOSITO", valor)

    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        montante_disponivel = self.saldo + self.limite_cheque_especial

        if valor > montante_disponivel:
            return False

        self.saldo -= valor

        self.registrar_transacao("SAQUE", valor)
        return True

    def cobrar_tarifa_mensal(self):
        if self.saldo >= self.tarifa_mensal:
            self.saldo -= self.tarifa_mensal
            if self.tarifa_mensal > 0:
                self.registrar_transacao("PAGAMENTO", self.tarifa_mensal)
            return True
        else:
            return False

    def cadastrar_chave_pix(self, chave):
            if chave not in self.chaves_pix:
               # if chave == self.cpf or chave == self.telefone or chave == self.email:
                self.chaves_pix.append(chave)
                return True
            else:
                return False

    def to_dict(self):
        return {
            "tipo": "ContaCorrente",
            **super().to_dict(),
            "limiteChequeEspecial": self.limite_cheque_especial,
            "tarifaMensal": self.tarifa_mensal,
            "chavesPix": self.chaves_pix,
            "transacoes": self.transacoes,
        }