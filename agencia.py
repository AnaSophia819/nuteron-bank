from cliente import Cliente # Importa a classe Cliente do arquivo cliente.py

# Criação da classe "Agencia" para ser instanciada
class Agencia:

    # Construtor com os dados iniciais da agência
    def __init__(self, numero, nome, endereco):
        self.numero = numero
        self.nome = nome
        self.endereco = endereco
        self.clientes = [] # Lista que guarda os clientes da agência criada, cada instância tem a sua

    # Função que adiciona um cliente à agência, com condicional para não ter clientes duplicados
    def adicionar_cliente(self, cliente):
        if cliente not in self.clientes:
            self.clientes.append(cliente)

    # Retorna a lsita de clientes da agência
    def get_clientes(self):
        return self.clientes

    # Converte o objeto Agencia e seus clientes em um dicionário para salvar no JSON
    def to_dict(self):
        """Converte o objeto Agencia para um dicionário (para salvar no JSON)"""
        return {
            "numero": self.numero,
            "nome": self.nome,
            "endereco": self.endereco,
            "clientes": [cliente.to_dict() for cliente in self.clientes], # Converte cada objeto Cliente da lista em dicionário usando list comprehension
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
    
