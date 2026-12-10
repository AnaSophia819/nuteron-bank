from cliente import Cliente # Importa a classe Cliente do arquivo cliente.py

# Criação da classe "Agencia" para ser instanciada
class Agencia:

    # Construtor com os dados iniciais da agência
    def __init__(self, numero, nome, endereco):
        self._numero = numero
        self._nome = nome
        self._endereco = endereco
        self.__clientes = [] # Lista que guarda os clientes da agência criada, cada instância tem a sua

    @property
    def numero(self):
        return self._numero

    @numero.setter
    def numero(self, numero):
        self._numero = numero

    @property
    def nome(self):
        return self._nome

    @nome.setter
    def nome(self, nome):
        self._nome = nome

    @property
    def endereco(self):
        return self._endereco

    @endereco.setter
    def endereco(self, endereco):
        self._endereco = endereco

    @property
    def clientes(self):
        return self.__clientes

    @clientes.setter
    def clientes(self, clientes):
        self.__clientes = clientes

    # Função que adiciona um cliente à agência, com condicional para não ter clientes duplicados
    def adicionar_cliente(self, cliente):
        if cliente not in self.__clientes:
            self.__clientes.append(cliente)

    # Retorna a lsita de clientes da agência
    def get_clientes(self):
        return self.__clientes

    # Converte o objeto Agencia e seus clientes em um dicionário para salvar no JSON
    def to_dict(self):
        """Converte o objeto Agencia para um dicionário (para salvar no JSON)"""
        return {
            "numero": self._numero,
            "nome": self._nome,
            "endereco": self._endereco,
            "clientes": [cliente.to_dict() for cliente in self.__clientes], # Converte cada objeto Cliente da lista em dicionário usando list comprehension
        }

    @classmethod
    def from_dict(cls, dados):
        # Reconstrói uma instância de Agencia (e seus clientes) a partir de um dicionário do JSON
        agencia = cls(
            numero=dados["numero"],
            nome=dados["nome"],
            endereco=dados["endereco"],
        )
        # Reconstrói cada objeto Cliente a partir da lista "clientes" (ou lista vazia se não houver)
        agencia.clientes = [Cliente.from_dict(cliente) for cliente in dados.get("clientes", [])]
        return agencia
    
