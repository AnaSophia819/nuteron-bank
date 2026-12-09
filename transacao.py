from datetime import datetime # Importa datetime para gerar a data e hora atual

class Transacao:
    # Conjunto com todos os tipos de transações aceitos pelo sistema
    tipos_validos = {
        "SAQUE",
        "DEPOSITO",
        "PAGAMENTO",
        "PIX_RECEBIDO",
        "PIX_ENVIADO",
        "RENDIMENTO",
        "TARIFA",
        "TRANSFERENCIA"
    }

    def __init__(self, tipo, valor, data=None):
        tipo = tipo.strip().upper()
        valor = float(valor)

        # Valida se o tipo de operação está na lista permitida e se o valor é maior que zero      
        if tipo not in self.tipos_validos:
            raise ValueError(f"Tipo de transação inválido: {tipo}")
        if valor <= 0:
            raise ValueError("O valor da transação deve ser maior que zero.")

        # Armazena os atributos validados e preenche com a data e hora atual caso nenhuma data seja passada
        self.tipo = tipo
        self.valor = valor
        self.data = data or datetime.now().isoformat()

    def to_dict(self):
        """Converte o objeto Transacao para um dicionário (para salvar no JSON)"""
        return {
            "tipo": self.tipo,
            "valor": self.valor,
            "data": self.data,
        }
    
    @classmethod
    def from_dict(cls, dados):
        return cls(
            tipo=dados["tipo"],
            valor=dados["valor"],
            data=dados["data"]
        )