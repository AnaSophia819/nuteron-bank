from cliente import Cliente

class Agencia:

    def __init__(self, numero, nome, endereco):
        self.numero = numero
        self.nome = nome
        self.endereco = endereco
        self.clientes = []

    def adicionar_cliente(self, cliente):
        if cliente not in self.clientes:
            self.clientes.append(cliente)

    def get_clientes(self):
        return self.clientes

    def to_dict(self):
        """Converte o objeto Agencia para um dicionário (para salvar no JSON)"""
        return {
            "numero": self.numero,
            "nome": self.nome,
            "endereco": self.endereco,
            "clientes": [cliente.to_dict() for cliente in self.clientes],
        }

    @classmethod
    def from_dict(cls, dados):
        agencia = cls(
            numero=dados["numero"],
            nome=dados["nome"],
            endereco=dados["endereco"],
        )
        agencia.clientes = [Cliente.from_dict(cliente) for cliente in dados.get("clientes", [])]
        return agencia
    
