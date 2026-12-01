from flask import Flask, request, render_template, url_for, redirect
from funcoes_auxiliares import carregar_agencia, salvar_agencia, encontrar_cliente, encontrar_conta
from conta import Conta
from agencia import Agencia
from cliente import Cliente
from conta import ContaCorrente, ContaPoupanca

app = Flask(__name__)




def pagina_erro(mensagem, status=400):
    return render_template("erro.html", mensagem=mensagem), status

@app.route('/')
def index():
    agencia = carregar_agencia()
    return render_template("index.html", agencia=agencia, clientes=agencia.clientes)


@app.route('/clientes/novo', methods=['GET', 'POST'])
def cadastrar():
    if request.method == "GET":
            return render_template("cliente_form.html")
    
    nome = request.form.get("nome", "").strip()
    cpf = request.form.get("cpf", "").strip()
    telefone = request.form.get("telefone", "").strip()
    email = request.form.get("email", "").strip()
    
    if not all((nome, cpf, telefone, email)):
        return pagina_erro("Preencha nome, CPF, telefone e e-mail.")
    
    agencia = carregar_agencia()
    if encontrar_cliente(agencia, cpf):
        return pagina_erro("Já existe um cliente cadastrado com esse CPF.")
    
    agencia.adicionarCliente(Cliente(nome, cpf, telefone, email))
    salvar_agencia(agencia)
    return redirect(url_for("index"))


@app.route("/clientes/<cpf>")
def detalhe_cliente(cpf):
    agencia = carregar_agencia()
    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    return render_template("cliente_detalhe.html", agencia=agencia, cliente=cliente, contas=cliente.contas_cliente)


@app.route("/clientes/<cpf>/contas/nova", methods=["GET", "POST"])
def nova_conta(cpf):
    agencia = carregar_agencia()
    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    if request.method == "GET":
        return render_template("conta_form.html", cliente=cliente, tipos_conta=("corrente", "poupanca"),)

    numero = request.form.get("numero", "").strip()
    tipo = request.form.get("tipo", "").strip().casefold()

    if not numero:
        return pagina_erro("Informe o número da conta.")

    if any(
        encontrar_conta(cliente_existente, numero)
        for cliente_existente in agencia.clientes
    ):
        return pagina_erro("Já existe uma conta com esse número nesta agência.")

    try:
        saldo = float(request.form.get("saldo", ""))
        if saldo < 0:
            return pagina_erro("O saldo inicial não pode ser negativo.")

        if tipo == "poupanca":
            conta = ContaPoupanca(numero, agencia.numero, saldo)
        elif tipo == "corrente":
            limite = float(request.form.get("limite_cheque_especial", ""))
            tarifa = float(request.form.get("tarifa_mensal", ""))
            if limite < 0 or tarifa < 0:
                return pagina_erro("Limite e tarifa não podem ser negativos.")
            conta = ContaCorrente(numero, agencia.numero, saldo, limite_cheque_especial=limite, tarifa_mensal=tarifa,)
        else:
            return pagina_erro("Tipo inválido. Escolha corrente ou poupança.")
    except ValueError:
        return pagina_erro("Saldo, limite e tarifa devem ser números válidos.")

    cliente.adicionarconta(conta)
    salvar_agencia(agencia)
    return redirect(url_for("detalhe_cliente", cpf=cpf))


#função feita com auxilio de inteligencia artificial para estruturar e evitar multiplos html, mas a lógica e implementação foram feitas por mim. Ass: Teógenis
def movimentar_conta(cpf, numero, operacao):
    agencia = carregar_agencia()
    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    conta = encontrar_conta(cliente, numero)
    if conta is None:
        return pagina_erro("Conta não encontrada.", 404)

    try:
        valor = float(request.form.get("valor", ""))
    except ValueError:
        return pagina_erro("Informe um valor numérico.")

    if valor <= 0:
        return pagina_erro("O valor deve ser maior que zero.")

    if operacao == "depositar":
        conta.depositar(valor)
    elif not conta.sacar(valor):
        return pagina_erro("Saldo insuficiente para realizar o saque.")

    salvar_agencia(agencia)
    return redirect(url_for("detalhe_cliente", cpf=cpf))


@app.route("/clientes/<cpf>/contas/<numero>/depositar", methods=["POST"],)
def depositar(cpf, numero):
    return movimentar_conta(cpf, numero, "depositar")


@app.route("/clientes/<cpf>/contas/<numero>/sacar", methods=["POST"],)
def sacar(cpf, numero):
    return movimentar_conta(cpf, numero, "sacar")


if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)