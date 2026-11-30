from abc import ABC, abstractmethod
from json_comandos import salvar_lista # Importar do arquivo de comandos do json a função "salvar_lista" 
from cliente import Cliente # Importar do arquivo "cliente" a classe "Cliente"

class Conta(ABC):
    
    def __init__(self, numero, agencia, saldo):
        self.numero = numero
        self.saldo = saldo
        self.agencia = agencia

    @property
    def cpf(self):
        return self.cliente.cpf

    @property
    def nome(self):
        return self.cliente.nome


    @abstractmethod
    def depositar(self, valor):
        pass

    @abstractmethod
    def sacar(self, valor):
        pass

        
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
            return conta

        if tipo == "ContaCorrente":
            conta = ContaCorrente(
                **campos_comuns,
                limite_cheque_especial=dados["limiteChequeEspecial"],
                tarifa_mensal=dados["tarifaMensal"],
            )
            conta.chaves_pix = dados.get("chavesPix", [])
            return conta

        raise ValueError(f"Tipo de conta inválido no JSON: {tipo!r}")

class ContaPoupanca(Conta):
    def __init__(self, numero, agencia, saldo):
        super().__init__(numero, agencia, saldo) 
        self.taxa_rendimento = 0.01 # Inicializa a lista de titulares extras como vazia

    def depositar(self, valor):
        valor = float(valor)
        self.saldo += valor
        return True, "Depósito realizado com sucesso"

    def sacar(self, valor):
        valor = float(valor)
        if self.saldo < valor:
            return False, "Saldo insuficiente. Informe um valor menor"
        else:
            self.saldo -= float(valor)
            return True, "Saque realizado com sucesso."

    def aplicar_rendimento(self):
        rendimento = self.saldo * self.taxa_rendimento
        self.saldo += rendimento

    def consultar_projecao_rendimento(self, meses):
        saldo_projetado = self.saldo
        for _ in range(meses):
            saldo_projetado += saldo_projetado * self.taxa_rendimento
        return saldo_projetado

    def regaste_total(self):
        saldo_resgatado = self.saldo
        self.saldo = 0.0
        return saldo_resgatado

    def to_dict(self):
        return {
            "tipo": "ContaPoupanca",
            **super().to_dict(),
            "taxaRendimento": self.taxa_rendimento,
        }
        
    
class ContaCorrente(Conta):
    def __init__(self, numero, agencia, saldo, limite_cheque_especial, tarifa_mensal):
        super().__init__(numero, agencia, saldo)
        self.limite_cheque_especial = limite_cheque_especial
        self.tarifa_mensal = tarifa_mensal
        self.chaves_pix = []

    def depositar(self, valor):
        valor = float(valor)
        self.saldo += valor
        return True, "Depósito realizado com sucesso."

    def sacar(self, valor):
        valor = float(valor)

        if valor > self.saldo:
            return False

        self.saldo -= valor
        return True

    def cobrar_tarifa_mensal(self):
        if self.saldo >= self.tarifa_mensal:
            self.saldo -= self.tarifa_mensal
            return True
        else:
            return False, "Saldo insuficiente para cobrar a tarifa mensal."

    def cadastrar_chave_pix(self, chave):
        if chave not in self.chaves_pix:
            self.chaves_pix.append(chave)
            return True, "Chave PIX cadastrada com sucesso."
        else:
            return False, "Chave PIX já cadastrada."

    def to_dict(self):
        return {
            "tipo": "ContaCorrente",
            **super().to_dict(),
            "limiteChequeEspecial": self.limite_cheque_especial,
            "tarifaMensal": self.tarifa_mensal,
            "chavesPix": self.chaves_pix,
        }