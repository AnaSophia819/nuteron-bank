class RelatorioAgencia:
    """Relátorio por agência, use com as funções auxiliares carregar_agencias() e encontrar_agencia() para obter a agência desejada"""
    # Construtor de RelatorioAgencia
    def __init__(self, agencia):
        self._agencia = agencia

    @property
    def agencia(self):
        return self._agencia

    @agencia.setter
    def agencia(self, agencia):
        self._agencia = agencia

    # Retorna a quantidade total de clientes cadastrados na agência
    def total_clientes(self):
        return len(self._agencia.clientes)

    # Retorna a quantidade total de clientes cadastrados na agência
    def total_contas(self):
        return sum(len(cliente.contas) for cliente in self._agencia.clientes)

    # Calcula o saldo total acumulado somando todas as contas vinculadas à agência
    def montante_total(self):
        return sum(conta.saldo for cliente in self._agencia.clientes for conta in cliente.contas)

    # Retorna uma lista de tuplas (nome, cpf) de todos os clientes da agência
    def listar_clientes(self):
        return [(cliente.nome, cliente.cpf) for cliente in self._agencia.clientes]
    
    # Retorna uma lista de tuplas (numero, saldo) de todas as contas da agência
    def listar_contas(self):
        return [(conta.numero, conta.saldo) for cliente in self._agencia.clientes for conta in cliente.contas]

# ---------------------------------------
#        RELATÓRIO GERAL DO BANCO
# ---------------------------------------
class RelatorioBanco:
    """Relátorio geral do banco, use com a função auxiliar carregar_agencias(), ela retorna uma lista com todas as agências cadastradas"""
    # Construtor de RelatorioBanco
    def __init__(self, agencias):
        self._agencias = agencias

    @property
    def agencias(self):
        return self._agencias

    @agencias.setter
    def agencias(self, agencias):
        self._agencias = agencias

    # Retorna a quantidade total de agências do banco
    def total_agencias(self):
        return len(self._agencias)

    # Soma o número de clientes de todas as agências do banco
    def total_clientes(self):
        return sum(len(agencia.clientes) for agencia in self._agencias)

    # Percorre todas as agências e clientes para contar o total geral de contas abertas
    def total_contas(self):
        return sum(len(cliente.contas) for agencia in self._agencias for cliente in agencia.clientes)

    # Percorre toda a hierarquia (agência -> cliente -> conta) e soma o montante total do banco
    def montante_total(self):
        return sum(conta.saldo for agencia in self._agencias for cliente in agencia.clientes for conta in cliente.contas)