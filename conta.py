from abc import ABC, abstractmethod # Permite criar classes abstratas e métodos obrigatórios para subclasses
from transacao import Transacao # Importa a classe Transacao do arquivo transacao.py
from datetime import date #importa a classe date do módulo datetime para lidar com datas

# Classe abstrata
class Conta(ABC):

    # Construtor da classe Conta
    def __init__(self, numero, agencia, saldo):
        self.numero = numero
        self.saldo = saldo
        self.agencia = agencia
        self.transacoes = []

    # Método abstrato depositar, obriga as subclasses a implementarem suas próprias regras
    @abstractmethod
    def depositar(self, valor):
        pass

    # Método abstrato sacar, obriga as subclasses a implementarem suas próprias regras
    @abstractmethod
    def sacar(self, valor):
        pass

    # Cria um objeto Transacao e o adiciona ao histórico da conta - usa a data atual se não for informada
    def registrar_transacao(self, tipo, valor, data_transacao=None):
        self.transacoes.append(Transacao(tipo, valor, data_transacao or date.today().isoformat()))


    # --- INTEGRAÇÃO COM JSON ---

    def to_dict(self):
        """Converte o objeto Conta para um dicionário (para salvar no JSON)"""
        return {
            "numero": self.numero,
            "saldo": self.saldo,
            "agencia": self.agencia,
        }

    # Reconstrói a subclasse correta (ContaPoupanca ou ContaCorrente) e suas transações a partir do JSON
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
            conta.taxa_rendimento = dados.get("taxaRendimento", 0.01)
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
        conta.transacoes = [Transacao.from_dict(transacao) for transacao in dados.get("transacoes", [])]
        return conta

# Subclasse ContaPoupanca
class ContaPoupanca(Conta):
    def __init__(self, numero, agencia, saldo):
        super().__init__(numero, agencia, saldo) # Chama o construtor da classe mãe (Conta)
        self.taxa_rendimento = 0.01 # Define a taxa de rendimento padrão

    # Adiciona um valor positivo ao saldo e registra a operação no extrato
    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self.saldo += valor
        self.registrar_transacao("DEPOSITO", valor)

    # Saca o valor apenas se houver saldo suficiente
    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        if self.saldo < valor:
            return False

        self.saldo -= valor
        self.registrar_transacao("SAQUE", valor)
        return True

    # Calcula e aplica o rendimento sobre o saldo atual e registra no histórico
    def aplicar_rendimento(self):
        rendimento = self.saldo * self.taxa_rendimento
        self.saldo += rendimento
        if rendimento > 0:
            self.registrar_transacao("RENDIMENTO", rendimento)

    # Simula o saldo futuro aolicando juros compostos durante a quantidade de meses informada
    def consultar_projecao_rendimento(self, meses):
        saldo_projetado = self.saldo
        for _ in range(meses):
            saldo_projetado += saldo_projetado * self.taxa_rendimento
        return saldo_projetado

    # Saca todo o saldo disponível na poupança, zerando a conta
    def resgate_total(self):
        saldo_resgatado = self.saldo
        self.saldo = 0.0
        if saldo_resgatado > 0:
            self.registrar_transacao("SAQUE", saldo_resgatado)
        return saldo_resgatado

    # Converte a ContaPoupanca em dicionário completo para salvar no JSON
    def to_dict(self):
        return {
            "tipo": "ContaPoupanca",
            **super().to_dict(),
            "taxaRendimento": self.taxa_rendimento,
            "transacoes": [transacao.to_dict() for transacao in self.transacoes],
        }
        
# Subclasse Conta Corrente 
class ContaCorrente(Conta):
    def __init__(self, numero, agencia, saldo, limite_cheque_especial, tarifa_mensal):
        super().__init__(numero, agencia, saldo)
        self.limite_cheque_especial = limite_cheque_especial
        self.tarifa_mensal = tarifa_mensal
        self.chaves_pix = [] # Lista das chaves PIX vinculadas a esta conta

    # Deposita um valor, se for positivo, na conta corrente e registra a transação
    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self.saldo += valor

        self.registrar_transacao("DEPOSITO", valor)

    # Deixa sacar até o limite total disponível (saldo em conta + cheque especial)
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

    # Desconta a tarifa de manutenção caso exista saldo suficiente
    def cobrar_tarifa_mensal(self):
        if self.saldo >= self.tarifa_mensal:
            self.saldo -= self.tarifa_mensal
            if self.tarifa_mensal > 0:
                self.registrar_transacao("PAGAMENTO", self.tarifa_mensal)
            return True
        else:
            return False

    # Adiciona uma nova chave PIX à conta
    def cadastrar_chave_pix(self, chave):
            if chave not in self.chaves_pix:
               # if chave == self.cpf or chave == self.telefone or chave == self.email:
                self.chaves_pix.append(chave)
                return True
            else:
                return False

    # Transfere valores por pix entre contas apenas usando o saldo real (sem cheque especial)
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

    # Converte a ContaCorrente em dicionário completo para salvar no JSON
    def to_dict(self):
        return {
            "tipo": "ContaCorrente",
            **super().to_dict(),
            "limiteChequeEspecial": self.limite_cheque_especial,
            "tarifaMensal": self.tarifa_mensal,
            "chavesPix": self.chaves_pix,
            "transacoes": [transacao.to_dict() for transacao in self.transacoes],
        }