class Cliente():

    # Construtor do cliente
    def __init__(self, nome, cpf, telefone, email):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email
        self.contas_cliente = []

    # Atualizar cadastro do cliente
    def atualizarcadastro(self, nome, cpf, telefone, email):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email

    def adicionar_conta(self, conta):
        if  conta not in self.contas_cliente:
            self.contas_cliente.append(conta)

    def remover_conta(self, conta):
        if conta in self.contas_cliente:
            self.contas_cliente.remove(conta)

    def get_contas(self):
        return self.contas_cliente

    def to_dict(self):
        return {
            "nome": self.nome,
            "cpf": self.cpf,
            "telefone": self.telefone,
            "email": self.email,
            "contas_cliente": [conta.to_dict() for conta in self.contas_cliente],
        }

    @classmethod
    def from_dict(cls, dados):
        from conta import Conta
        cliente = cls(
            nome=dados["nome"],
            cpf=dados["cpf"],
            telefone=dados["telefone"],
            email=dados["email"],
        )
        cliente.contas_cliente = [Conta.from_dict(conta) for conta in dados.get("contas_cliente", [])]
        return cliente  
    