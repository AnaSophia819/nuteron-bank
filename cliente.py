class Cliente():

    # Construtor do cliente
    def __init__(self, nome, cpf, telefone, email):
        self._nome = nome
        self.__cpf = cpf
        self._telefone = telefone
        self._email = email
        self.__contas = []

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, nome):
        self._nome = nome

    @property
    def cpf(self):
        return self.__cpf

    @cpf.setter
    def cpf(self, cpf):
        self.__cpf = cpf

    @property
    def telefone(self):
        return self._telefone

    @telefone.setter
    def telefone(self, telefone):
        self._telefone = telefone

    @property
    def email(self):
        return self._email

    @email.setter
    def email(self, email):
        self._email = email

    @property
    def contas(self):
        return self.__contas

    @contas.setter
    def contas(self, contas):
        self.__contas = contas

    # Atualizar cadastro do cliente
    def atualizarcadastro(self, nome, cpf, telefone, email):
        self._nome = nome
        self.__cpf = cpf
        self._telefone = telefone
        self._email = email

    # Adiciona uma nova conta ao cliente, evitando duplicidade na lista
    def adicionar_conta(self, conta):
        if conta not in self.__contas:
            self.__contas.append(conta)

    # Remove uma conta vinculada ao cliente, caso ela exista na lista
    def remover_conta(self, conta):
        if conta in self.__contas:
            self.__contas.remove(conta)

    # Retorna as contas do cliente
    def get_contas(self):
        return self.__contas

    # Converte o objeto Cliente e suas contas em um dicionário para salvar no JSON
    def to_dict(self):
        return {
            "nome": self._nome,
            "cpf": self.__cpf,
            "telefone": self._telefone,
            "email": self._email,
            "contas": [conta.to_dict() for conta in self.__contas],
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
    