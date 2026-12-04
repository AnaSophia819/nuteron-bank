class RelatorioAgencia:
    """Relátorio por agência, use com as funções auxiliares carregar_agencias() e encontrar_agencia() para obter a agência desejada"""
    def __init__(self, agencia):
        self.agencia = agencia

    def total_clientes(self):
        return len(self.agencia.clientes)

    def total_contas(self):
        return sum(len(cliente.contas) for cliente in self.agencia.clientes)

    def montante_total(self):
        return sum(conta.saldo for cliente in self.agencia.clientes for conta in cliente.contas)

    def listar_clientes(self):
        return [(cliente.nome, cliente.cpf) for cliente in self.agencia.clientes]

    def listar_contas(self):
        return [(conta.numero, conta.saldo) for cliente in self.agencia.clientes for conta in cliente.contas]

class RelatorioBanco:
    """Relátorio geral do banco, use com a função auxiliar carregar_agencias(), ela retorna uma lista com todas as agências cadastradas"""
    def __init__(self, agencias):
        self.agencias = agencias

    def total_agencias(self):
        return len(self.agencias)

    def total_clientes(self):
        return sum(len(agencia.clientes) for agencia in self.agencias)

    def total_contas(self):
        return sum(len(cliente.contas) for agencia in self.agencias for cliente in agencia.clientes)

    def montante_total(self):
        return sum(conta.saldo for agencia in self.agencias for cliente in agencia.clientes for conta in cliente.contas)