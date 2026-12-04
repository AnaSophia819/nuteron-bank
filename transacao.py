from datetime import datetime

class Transacao:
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
                
        if tipo not in self.tipos_validos:
            raise ValueError(f"Tipo de transação inválido: {tipo}")
        if valor <= 0:
            raise ValueError("O valor da transação deve ser maior que zero.")
        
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