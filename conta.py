from abc import ABC, abstractmethod # Permite criar classes abstratas e métodos obrigatórios para subclasses
from transacao import Transacao # Importa a classe Transacao do arquivo transacao.py
from datetime import date #importa a classe date do módulo datetime para lidar com datas

# Classe abstrata
class Conta(ABC):

    # Construtor da classe Conta
    def __init__(self, numero, agencia, saldo):
        self._numero = numero
        self._saldo = saldo
        self._agencia = agencia
        self._transacoes = []

    @property
    def numero(self):
        return self._numero

    @numero.setter
    def numero(self, numero):
        self._numero = numero

    @property
    def saldo(self):
        return self._saldo

    @saldo.setter
    def saldo(self, saldo):
        self._saldo = saldo

    @property
    def agencia(self):
        return self._agencia

    @agencia.setter
    def agencia(self, agencia):
        self._agencia = agencia

    @property
    def transacoes(self):
        return self._transacoes

    @transacoes.setter
    def transacoes(self, transacoes):
        self._transacoes = transacoes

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
        self._transacoes.append(Transacao(tipo, valor, data_transacao or date.today().isoformat()))


    # --- INTEGRAÇÃO COM JSON ---

    def to_dict(self):
        """Converte o objeto Conta para um dicionário (para salvar no JSON)"""
        return {
            "numero": self._numero,
            "saldo": self._saldo,
            "agencia": self._agencia,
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
        self._taxa_rendimento = 0.01 # Define a taxa de rendimento padrão

    @property
    def taxa_rendimento(self):
        return self._taxa_rendimento

    @taxa_rendimento.setter
    def taxa_rendimento(self, taxa_rendimento):
        self._taxa_rendimento = taxa_rendimento

    # Adiciona um valor positivo ao saldo e registra a operação no extrato
    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self._saldo += valor
        self.registrar_transacao("DEPOSITO", valor)

    # Saca o valor apenas se houver saldo suficiente
    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        if self._saldo < valor:
            return False

        self._saldo -= valor
        self.registrar_transacao("SAQUE", valor)
        return True

    # Calcula e aplica o rendimento sobre o saldo atual e registra no histórico
    def aplicar_rendimento(self):
        rendimento = self._saldo * self._taxa_rendimento
        self._saldo += rendimento
        if rendimento > 0:
            self.registrar_transacao("RENDIMENTO", rendimento)

    # Simula o saldo futuro aolicando juros compostos durante a quantidade de meses informada
    def consultar_projecao_rendimento(self, meses):
        saldo_projetado = self._saldo
        for _ in range(meses):
            saldo_projetado += saldo_projetado * self._taxa_rendimento
        return saldo_projetado

    # Saca todo o saldo disponível na poupança, zerando a conta
    def resgate_total(self):
        saldo_resgatado = self._saldo
        self._saldo = 0.0
        if saldo_resgatado > 0:
            self.registrar_transacao("SAQUE", saldo_resgatado)
        return saldo_resgatado

    # Converte a ContaPoupanca em dicionário completo para salvar no JSON
    def to_dict(self):
        return {
            "tipo": "ContaPoupanca",
            **super().to_dict(),
            "taxaRendimento": self._taxa_rendimento,
            "transacoes": [transacao.to_dict() for transacao in self._transacoes],
        }
        
# Subclasse Conta Corrente 
class ContaCorrente(Conta):
    def __init__(self, numero, agencia, saldo, limite_cheque_especial, tarifa_mensal):
        super().__init__(numero, agencia, saldo)
        self._limite_cheque_especial = limite_cheque_especial
        self._tarifa_mensal = tarifa_mensal
        self.__chaves_pix = [] # Lista das chaves PIX vinculadas a esta conta

    @property
    def limite_cheque_especial(self):
        return self._limite_cheque_especial

    @limite_cheque_especial.setter
    def limite_cheque_especial(self, limite_cheque_especial):
        self._limite_cheque_especial = limite_cheque_especial

    @property
    def tarifa_mensal(self):
        return self._tarifa_mensal

    @tarifa_mensal.setter
    def tarifa_mensal(self, tarifa_mensal):
        self._tarifa_mensal = tarifa_mensal

    @property
    def chaves_pix(self):
        return self.__chaves_pix

    @chaves_pix.setter
    def chaves_pix(self, chaves_pix):
        self.__chaves_pix = chaves_pix

    # Deposita um valor, se for positivo, na conta corrente e registra a transação
    def depositar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do depósito deve ser maior que zero.")

        self._saldo += valor

        self.registrar_transacao("DEPOSITO", valor)

    # Deixa sacar até o limite total disponível (saldo em conta + cheque especial)
    def sacar(self, valor):
        valor = float(valor)
        if valor <= 0:
            raise ValueError("O valor do saque deve ser maior que zero.")
        montante_disponivel = self._saldo + self._limite_cheque_especial

        if valor > montante_disponivel:
            return False

        self._saldo -= valor

        self.registrar_transacao("SAQUE", valor)
        return True

    # Desconta a tarifa de manutenção caso exista saldo suficiente
    def cobrar_tarifa_mensal(self):
        if self._saldo >= self._tarifa_mensal:
            self._saldo -= self._tarifa_mensal
            if self._tarifa_mensal > 0:
                self.registrar_transacao("PAGAMENTO", self._tarifa_mensal)
            return True
        else:
            return False

    # Adiciona uma nova chave PIX à conta
    def cadastrar_chave_pix(self, chave):
            if chave not in self.__chaves_pix:
               # if chave == self.cpf or chave == self.telefone or chave == self.email:
                self.__chaves_pix.append(chave)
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
            if self._saldo < valor:
                return False
    
            data_transacao = date.today().isoformat()
            self._saldo -= valor
            conta_destino.saldo += valor
            self.registrar_transacao("PIX_ENVIADO", valor, data_transacao)
            conta_destino.registrar_transacao("PIX_RECEBIDO", valor, data_transacao)
            return True

    # Converte a ContaCorrente em dicionário completo para salvar no JSON
    def to_dict(self):
        return {
            "tipo": "ContaCorrente",
            **super().to_dict(),
            "limiteChequeEspecial": self._limite_cheque_especial,
            "tarifaMensal": self._tarifa_mensal,
            "chavesPix": self.__chaves_pix,
            "transacoes": [transacao.to_dict() for transacao in self._transacoes],
        }