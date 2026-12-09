class Cliente():

    # Construtor do cliente
    def __init__(self, nome, cpf, telefone, email):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email
        self.contas = []

    # Atualizar cadastro do cliente
    def atualizarcadastro(self, nome, cpf, telefone, email):
        self.nome = nome
        self.cpf = cpf
        self.telefone = telefone
        self.email = email

    # Adiciona uma nova conta ao cliente, evitando duplicidade na lista
    def adicionar_conta(self, conta):
        if  conta not in self.contas:
            self.contas.append(conta)

    # Remove uma conta vinculada ao cliente, caso ela exista na lista
    def remover_conta(self, conta):
        if conta in self.contas:
            self.contas.remove(conta)

    # Retorna as contas do cliente
    def get_contas(self):
        return self.contas

    # Converte o objeto Cliente e suas contas em um dicionário para salvar no JSON
    def to_dict(self):
        return {
            "nome": self.nome,
            "cpf": self.cpf,
            "telefone": self.telefone,
            "email": self.email,
            "contas": [conta.to_dict() for conta in self.contas],
        }

    # Reconstrói uma instância de Cliente (e suas contas) a partir de um dicionário do JSON
    @classmethod
    def from_dict(cls, dados):
        from conta import Conta
        cliente = cls(
            nome=dados["nome"],
            cpf=dados["cpf"],
            telefone=dados["telefone"],
            email=dados["email"],
        )
        cliente.contas = [Conta.from_dict(conta) for conta in dados.get("contas", [])]
        return cliente  
    