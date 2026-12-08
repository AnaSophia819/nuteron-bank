from flask import Flask, request, render_template, url_for, redirect, session
from funcoes_auxiliares import (carregar_agencias, salvar_agencias, encontrar_agencia, encontrar_cliente, encontrar_conta, encontrar_contas_com_chave_pix, gerar_dashboard_admin, validar_cpf)
from cliente import Cliente
from conta import ContaPoupanca, ContaCorrente
from graficos import plot_dashboard_agencia, plot_dashboard_banco, plot_dashboard_cliente

app = Flask(__name__)
app.secret_key = "chave-secreta-nuteron-bank"

ADMIN_USUARIO = "admin"
ADMIN_SENHA = "1234"

def pagina_erro(mensagem, status=400):
    return render_template("erro.html", mensagem=mensagem), status

@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "GET":
        return render_template("index.html")

    agencias = carregar_agencias()
    agencia_numero = request.form.get("agencia_numero", "").strip()
    cpf = request.form.get("cpf", "").strip()

    if not agencia_numero or not cpf:
        return pagina_erro("Informe o número da agência e o CPF.")

    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado nesta agência.", 404)

    return redirect(url_for("detalhe_cliente", agencia_numero=agencia.numero, cpf=cliente.cpf))

@app.route("/clientes/novo", methods=["GET", "POST"])
def cadastrar():
    if request.method == "GET":
        return render_template("cliente_form.html")

    agencias = carregar_agencias()
    agencia_numero = request.form.get("agencia_numero", "").strip()
    nome = request.form.get("nome", "").strip()
    cpf = request.form.get("cpf", "").strip()
    telefone = request.form.get("telefone", "").strip()
    email = request.form.get("email", "").strip()

    if not all((agencia_numero, nome, cpf, telefone, email)):
        return pagina_erro("Preencha agência, nome, cpf, telefone e e-mail.")

    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    if encontrar_cliente(agencia, cpf):
        return pagina_erro("Já existe um cliente cadastrado com esse CPF.")

    if not validar_cpf(cpf):
        return pagina_erro("CPF inválido. Verifique os dígitos informados.", 400)

    agencia.adicionar_cliente(Cliente(nome,cpf,telefone,email))
    salvar_agencias(agencias)

    return redirect(url_for("detalhe_cliente", agencia_numero=agencia.numero, cpf=cpf))


@app.route("/agencias/<agencia_numero>/clientes/<cpf>")
def detalhe_cliente(agencia_numero, cpf):
    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    graficos = plot_dashboard_cliente(cliente)
    return render_template(
        "cliente_detalhe.html",
        agencia=agencia,
        cliente=cliente,
        contas=cliente.contas,
        graficos=graficos,
        titulo_graficos="Meus gráficos",
    )


@app.route("/agencias/<agencia_numero>/clientes/<cpf>/contas/nova", methods=["GET", "POST"])
def nova_conta(agencia_numero, cpf):
    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    if request.method == "GET":
        return render_template("conta_form.html", agencia=agencia, cliente=cliente, tipos_conta=("corrente", "poupanca"),)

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

    cliente.adicionar_conta(conta)
    salvar_agencias(agencias)
    return redirect(url_for("detalhe_cliente", agencia_numero=agencia_numero, cpf=cpf))


#função feita com auxilio de inteligencia artificial para estruturar e evitar multiplos html, mas a lógica e implementação foram feitas por mim. Ass: Teógenis
def movimentar_conta(agencia_numero, cpf, numero, operacao):
    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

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

    salvar_agencias(agencias)
    return redirect(url_for("detalhe_cliente", agencia_numero=agencia_numero, cpf=cpf))


@app.route("/agencias/<agencia_numero>/clientes/<cpf>/contas/<numero>/depositar", methods=["POST"])
def depositar(agencia_numero, cpf, numero):
    return movimentar_conta(agencia_numero, cpf, numero, "depositar")


@app.route("/agencias/<agencia_numero>/clientes/<cpf>/contas/<numero>/sacar", methods=["POST"])
def sacar(agencia_numero, cpf, numero):
    return movimentar_conta(agencia_numero, cpf, numero, "sacar")


@app.route("/agencias/<agencia_numero>/clientes/<cpf>/contas/<numero>/pix", methods=["POST"])
def cadastrar_chave_pix(agencia_numero, cpf, numero):
    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    conta = encontrar_conta(cliente, numero)
    if conta is None:
        return pagina_erro("Conta não encontrada.", 404)

    if not isinstance(conta, ContaCorrente):
        return pagina_erro("Chaves PIX só podem ser cadastradas em contas poupança.")

    chave = request.form.get("chave", "").strip()
    if not chave:
        return pagina_erro("Informe uma chave PIX.")

    if any(outra_conta is not conta for outra_conta in encontrar_contas_com_chave_pix(agencias, chave)):
        return pagina_erro("Esta chave PIX já está cadastrada em outra conta.")

    if not conta.cadastrar_chave_pix(chave):
        return pagina_erro("Esta chave PIX já está cadastrada nesta conta.")

    salvar_agencias(agencias)
    return redirect(url_for("detalhe_cliente", agencia_numero=agencia_numero, cpf=cpf))


@app.route("/agencias/<agencia_numero>/clientes/<cpf>/contas/<numero>/pix/enviar", methods=["POST"])
def enviar_pix(agencia_numero, cpf, numero):
    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    cliente = encontrar_cliente(agencia, cpf)
    if cliente is None:
        return pagina_erro("Cliente não encontrado.", 404)

    conta_origem = encontrar_conta(cliente, numero)
    if conta_origem is None:
        return pagina_erro("Conta de origem não encontrada.", 404)

    chave_destino = request.form.get("chave_destino", "").strip()
    if not chave_destino:
        return pagina_erro("Informe a chave PIX de destino.")

    try:
        valor = float(request.form.get("valor", ""))
    except ValueError:
        return pagina_erro("Informe um valor numérico.")

    if valor <= 0:
        return pagina_erro("O valor do PIX deve ser maior que zero.")

    contas_destino = encontrar_contas_com_chave_pix(agencias, chave_destino)

    if not contas_destino:
        return pagina_erro("Não foi encontrada uma conta para essa chave PIX.")
    if len(contas_destino) > 1:
        return pagina_erro("A chave PIX está vinculada a mais de uma conta.")

    conta_destino = contas_destino[0]
    if conta_destino is conta_origem:
        return pagina_erro("Não é possível transferir PIX para a mesma conta.")

    if not conta_origem.transferir_pix(conta_destino, valor):
        return pagina_erro("Saldo insuficiente para realizar o PIX.")

    salvar_agencias(agencias)
    return redirect(url_for("detalhe_cliente", agencia_numero=agencia_numero, cpf=cpf))

# Área do administrador
# Aprendendo a usar o session

@app.route("/adm/login", methods=["GET", "POST"])
def admin_login():
    if request.method == "GET":
        return render_template("admin_login.html")

    usuario = request.form.get("usuario", "").strip()
    senha = request.form.get("senha", "").strip()

    if usuario == ADMIN_USUARIO and senha == ADMIN_SENHA:
        session["is_admin"] = True
        return redirect(url_for("admin_painel"))

    return pagina_erro("Usuário ou senha de adminstrador inválidos.", 401)

@app.route("/admin")
def admin_painel():
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))

    agencias = carregar_agencias()
    dashboard = gerar_dashboard_admin(agencias)
    graficos = plot_dashboard_banco(agencias)
    return render_template(
        "admin_painel.html",
        agencias=agencias,
        dashboard=dashboard,
        graficos=graficos,
        titulo_graficos="Gráficos do banco",
    )

@app.route("/admin/agencias/<agencia_numero>")
def admin_detalhe_agencia(agencia_numero):
    if not session.get("is_admin"):
        return redirect(url_for("admin_login"))

    agencias = carregar_agencias()
    agencia = encontrar_agencia(agencias, agencia_numero)
    if agencia is None:
        return pagina_erro("Agência não encontrada.", 404)

    graficos = plot_dashboard_agencia(agencia)
    return render_template(
        "agencia_detalhe.html",
        agencia=agencia,
        clientes=agencia.clientes,
        graficos=graficos,
        titulo_graficos="Gráficos da agência",
    )

@app.route("/admin/logout")
def admin_logout():
    session.pop("is_admin", None)
    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True, host="127.0.0.1", port=5000)