# # Bibliotecas para manipulação numérica e gráficos
import numpy as np
import pandas as pd
import plotly.express as px
import statsmodels.api as sm

# Importa a classe ContaPoupanca do arquivo conta.py
from conta import ContaPoupanca

# Conjuntos que classificam cada tipo de movimentação
TIPOS_ENTRADA = {"DEPOSITO", "PIX_RECEBIDO", "RENDIMENTO"}
TIPOS_SAIDA = {"SAQUE", "PAGAMENTO", "PIX_ENVIADO", "TARIFA", "TRANSFERENCIA"}

# -----------------------------------------------------
#   EXTRAÇÃO E PREPARAÇÃO DOS DADOS (PANDAS / NUMPY)
# ------------------------------------------------------

#Reúne as contas de todos os clientes vinculados a uma agência
def contas_da_agencia(agencia):
    # Faz uma única lista de todas as contas de todos os clientes de uma agência
    return [conta for cliente in agencia.clientes for conta in cliente.contas]

# Converte o histórico das contas em um DataFrame com dados das transações para análise dos gráficos
def obter_transacoes(contas):
    registros = [
        {
            #Padroniza a data para operações de agrupamento e ordenação
            "data": pd.to_datetime(transacao.data),
            "tipo": transacao.tipo,
            "valor": float(transacao.valor),}
        for conta in contas for transacao in conta.transacoes]
    
    return pd.DataFrame(registros, columns=["data", "tipo", "valor"])

#Função escrita com auxílio de Inteligência artificia ass: Teógenis
def adicionar_natureza(transacoes):
    tipos_conhecidos = TIPOS_ENTRADA | TIPOS_SAIDA
    tipos_desconhecidos = set(transacoes["tipo"]) - tipos_conhecidos
    #Interrompe a análise se houver tipos sem classificação definida
    if tipos_desconhecidos:
        raise ValueError(
            "Não foi possível classificar os tipos de transação: "
            + ", ".join(sorted(tipos_desconhecidos))
        )

    resultado = transacoes.copy()
    resultado["natureza"] = np.where(
        resultado["tipo"].isin(TIPOS_ENTRADA), "Entradas", "Saídas"
    )
    resultado["impacto"] = np.where(
        resultado["natureza"] == "Entradas",
        resultado["valor"],
        -resultado["valor"],
    )
    return resultado


#Estima a evolução diária do saldo usando o saldo atual e o histórico de movimentações
def evolucao_saldo(contas, transacoes):
    movimentacoes = adicionar_natureza(transacoes)
    saldo_atual = sum(float(conta.saldo) for conta in contas)
    saldo_inicial_estimado = saldo_atual - sum(movimentacoes["impacto"])
    
    #Soma o impacto de todas as movimentações feitas em cada data
    evolucao = (movimentacoes.groupby("data", as_index=False)["impacto"].sum().sort_values("data"))
    
    evolucao["saldo_total"] = (saldo_inicial_estimado + evolucao["impacto"].cumsum())
    return evolucao


#Cria um gráfico de pizza com os saldos positivos agrupados por tipo de conta
def plot_distribuicao_contas(contas):
    saldos = pd.DataFrame(
        [
            {
                "tipo": "Poupança" if isinstance(conta, ContaPoupanca) else "Corrente",
                "saldo": float(conta.saldo),}
            for conta in contas
        ], columns=["tipo", "saldo"],)
    
    if saldos.empty:
        return None

    saldos_por_tipo = saldos.groupby("tipo", as_index=False)["saldo"].sum()
    saldos_positivos = saldos_por_tipo[saldos_por_tipo["saldo"] > 0]
    if saldos_positivos.empty:
        return None

    return px.pie(
        saldos_positivos,
        values="saldo",
        names="tipo",
        title="Distribuição dos saldos positivos por tipo de conta",
        color_discrete_sequence=["#4CAF50", "#2196F3"],
        hole=0.3,
    )


#Compara mensalmente os valores de entradas e saídas das contas
def plot_movimentacao_mensal(contas):
    transacoes = obter_transacoes(contas)
    if transacoes.empty:
        return None

    transacoes = adicionar_natureza(transacoes)
    transacoes["mes"] = transacoes["data"].dt.strftime("%Y-%m")
    movimentacao_mensal = (transacoes.groupby(["mes", "natureza"], as_index=False)["valor"].sum())

    return px.bar(
        movimentacao_mensal,
        x="mes",
        y="valor",
        color="natureza",
        barmode="group",
        title="Movimentação Financeira Mensal",
        labels={"mes": "Mês", "valor": "Valor (R$)", "natureza": "Movimento"},
        color_discrete_map={"Entradas": "green", "Saídas": "red"},
    )


#Mostra a evolução estimada do saldo total ao longo das datas com transações
def plot_evolucao_temporal(contas):
    contas = list(contas)
    transacoes = obter_transacoes(contas)
    if transacoes.empty:
        return None

    evolucao = evolucao_saldo(contas, transacoes)
    return px.line(
        evolucao,
        x="data",
        y="saldo_total",
        markers=True,
        title="Evolução estimada do saldo total",
        labels={"data": "Data", "saldo_total": "Saldo total (R$)"},
        color_discrete_sequence=["purple"],
    )


#Calcula a tendência dos saldos e prepara o gráfico correspondente
def plot_tendencia_saldo(contas):
    contas = list(contas)
    transacoes = obter_transacoes(contas)
    if transacoes.empty:
        return None, "Não há transações suficientes para calcular a tendência."

    dias = evolucao_saldo(contas, transacoes)[["data", "saldo_total"]].copy()
    dias["dias_desde_inicio"] = (dias["data"] - dias["data"].min()).dt.days + 1
    if len(dias) < 2:
        return None, "A tendência precisa de movimentações em pelo menos dois dias."

    matriz = sm.add_constant(dias["dias_desde_inicio"].to_numpy())
    #Ajusta uma reta aos saldos registrados para identificar a tendência
    resultado = sm.OLS(dias["saldo_total"].to_numpy(), matriz).fit()
    inclinacao = float(resultado.params[1])
    if inclinacao > 0:
        diagnostico = (f"Tendência positiva: crescimento médio de R$ {inclinacao:.2f} por dia.")
    elif inclinacao < 0:
        diagnostico = (f"Tendência negativa: queda média de R$ {abs(inclinacao):.2f} por dia.")
    else:
        diagnostico = "Tendência estável no período."

    figura = px.scatter(
        dias,
        x="dias_desde_inicio",
        y="saldo_total",
        trendline="ols",
        title="Tendência do saldo total (regressão linear)",
        labels={
            "dias_desde_inicio": "Dias desde o início",
            "saldo_total": "Saldo total (R$)",},
        trendline_color_override="red",
    )
    return figura, diagnostico


def plot_dashboard(contas):
    """Prepara gráficos para uma lista de contas, sem misturar escopos."""
    contas = list(contas)
    figuras = {
        "distribuicao": plot_distribuicao_contas(contas),
        "movimentacao": plot_movimentacao_mensal(contas),
        "evolucao": plot_evolucao_temporal(contas),
    }
    figuras["tendencia"], diagnostico = plot_tendencia_saldo(contas)
    #Mantém apenas os gráficos que têm dados disponíveis para exibição
    figuras = {nome: figura for nome, figura in figuras.items() if figura is not None}

    graficos_html = {}
    for nome, figura in figuras.items():
        figura.update_layout(height=380)
        #Inclui os recursos do Plotly apenas no primeiro gráfico
        graficos_html[nome] = figura.to_html(
            full_html=False,
            default_height="380px",
            include_plotlyjs="cdn" if not graficos_html else False,
        )

    saldos_por_tipo = pd.DataFrame(
        [
            {
                "tipo": "Poupança" if isinstance(conta, ContaPoupanca) else "Corrente",
                "saldo": float(conta.saldo),
            }
            for conta in contas
        ],
        columns=["tipo", "saldo"],
    )
    saldos_positivos = (
        saldos_por_tipo.groupby("tipo")["saldo"].sum()
        if not saldos_por_tipo.empty
        else pd.Series(dtype=float)
    )
    return {
        "tem_contas": bool(contas),
        "tem_saldos_positivos": bool((saldos_positivos > 0).any()),
        "tem_transacoes": not obter_transacoes(contas).empty,
        "diagnostico_tendencia": diagnostico,
        **graficos_html,
    }


#Combina as contas de todas as agências para montar o painel do banco
def plot_dashboard_banco(agencias):
    contas = [conta for agencia in agencias for conta in contas_da_agencia(agencia)]
    return plot_dashboard(contas)


#Monta o painel usando somente as contas da agência informada
def plot_dashboard_agencia(agencia):
    return plot_dashboard(contas_da_agencia(agencia))


#Monta o painel usando somente as contas do cliente informado
def plot_dashboard_cliente(cliente):
    return plot_dashboard(cliente.contas)
