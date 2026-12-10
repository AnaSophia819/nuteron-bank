# Nuteron Bank

Sistema bancário web desenvolvido em **Python** com **Flask**, como projeto da disciplina **Programação A**. O projeto aplica os principais conceitos de **Programação Orientada a Objetos** (classes, encapsulamento, herança, polimorfismo e classes abstratas), **persistência de dados em JSON** e **análise de dados com gráficos interativos** (pandas, NumPy, statsmodels e Plotly).

---

## Sumário

- [Visão geral](#visão-geral)
- [Funcionalidades](#funcionalidades)
- [Tecnologias utilizadas](#tecnologias-utilizadas)
- [Estrutura do projeto](#estrutura-do-projeto)
- [Pré-requisitos](#pré-requisitos)
- [Instalação](#instalação)
- [Como executar](#como-executar)
- [Como usar o sistema](#como-usar-o-sistema)
- [Rotas da aplicação](#rotas-da-aplicação)
- [Arquitetura e modelo de classes](#arquitetura-e-modelo-de-classes)
- [Regras de negócio](#regras-de-negócio)
- [Persistência de dados](#persistência-de-dados)
- [Gráficos e análises](#gráficos-e-análises)
- [Testes automatizados](#testes-automatizados)
- [Solução de problemas](#solução-de-problemas)
- [Créditos](#créditos)

---

## Visão geral

O **Nuteron Bank** simula a operação de um banco com várias agências. Cada agência possui clientes, e cada cliente pode ter contas **correntes** e **poupanças**. Pelo navegador, o cliente consulta seus dados, movimenta suas contas e acompanha gráficos financeiros; o administrador tem uma visão consolidada de todo o banco.

O projeto acompanha uma base de dados de exemplo (`dados_bancarios.json`) com **15 agências, 2.200 clientes, 2.927 contas e 7.280 transações** fictícias, pronta para uso e testes.

---

## Funcionalidades

### Área do cliente
- **Acesso por agência + CPF** (sem senha).
- **Cadastro de novos clientes** com validação de CPF (dígitos verificadores) e bloqueio de CPF duplicado na agência.
- **Abertura de contas** corrente ou poupança, com número único dentro da agência.
- **Depósito** e **saque** em qualquer conta.
- **Cadastro de chaves PIX** em contas correntes.
- **Transferência via PIX** entre contas, localizando o destino pela chave.
- **Painel de gráficos pessoais**: distribuição de saldos, movimentação mensal, evolução e tendência do saldo.

### Área do administrador
- Login com sessão (`/adm/login`).
- **Dashboard geral**: total de clientes, total de contas, saldo total, saldo médio, maior e menor saldo.
- **Gráficos de todo o banco** e **gráficos por agência**.
- Listagem de agências, clientes e acesso aos detalhes de cada cliente.
- Cadastro de clientes pelo painel.

---

## Tecnologias utilizadas

| Tecnologia | Uso no projeto |
|---|---|
| **Python 3.10+** | Linguagem principal |
| **Flask** (≥ 3.0) | Servidor web, rotas, sessões e templates Jinja2 |
| **pandas** | Organização das transações em DataFrames |
| **NumPy** | Classificação de entradas/saídas e cálculo de impacto no saldo |
| **statsmodels** | Regressão linear (OLS) para a tendência do saldo |
| **Plotly** | Gráficos interativos renderizados em HTML |
| **pytest** | Testes automatizados |
| **HTML + CSS** | Interface (templates em `templates/` e estilo em `static/style.css`) |
| **JSON** | Armazenamento dos dados (`dados_bancarios.json`) |

---

## Estrutura do projeto

```
nuteron-bank/
├── app.py                  # Aplicação Flask: rotas do site e da área administrativa
├── agencia.py              # Classe Agencia
├── cliente.py              # Classe Cliente
├── conta.py                # Classes Conta (abstrata), ContaPoupanca e ContaCorrente
├── transacao.py            # Classe Transacao (extrato)
├── funcoes_auxiliares.py   # Leitura/gravação do JSON, buscas, dashboard admin e validação de CPF
├── relatorio.py            # RelatorioAgencia e RelatorioBanco
├── graficos.py             # Geração dos gráficos (pandas, NumPy, statsmodels, Plotly)
├── dados_bancarios.json    # Base de dados de exemplo
├── requirements.txt        # Dependências do projeto
├── pytest.ini              # Configuração do pytest
├── static/
│   └── style.css           # Estilos da interface
├── templates/
│   ├── index.html              # Tela de acesso do cliente
│   ├── cliente_form.html       # Cadastro de cliente
│   ├── cliente_detalhe.html    # Painel do cliente (contas, operações e gráficos)
│   ├── conta_form.html         # Abertura de conta
│   ├── admin_login.html        # Login do administrador
│   ├── admin_painel.html       # Painel do administrador
│   ├── agencia_detalhe.html    # Detalhes e gráficos de uma agência
│   ├── graficos.html           # Bloco reutilizável de gráficos
│   └── erro.html               # Página de erro padrão
└── test/
    ├── test_agencia.py
    ├── test_cliente.py
    └── test_conta.py
```

---

## Pré-requisitos

- **Python 3.10 ou superior** (desenvolvido e verificado com Python 3.12)
- **pip** (gerenciador de pacotes do Python)
- Um navegador web atualizado
- **Conexão com a internet** na primeira visualização dos gráficos: a biblioteca Plotly.js é carregada por CDN

Para conferir a versão do Python:

```bash
python --version
```

---

## Instalação

**1. Baixe o projeto** (clonando o repositório ou extraindo o `.zip`) e entre na pasta:

```bash
cd nuteron-bank-main
```

**2. Crie e ative um ambiente virtual:**

```bash
# Linux / macOS
python3 -m venv venv
source venv/bin/activate

# Windows (PowerShell)
python -m venv venv
venv\Scripts\Activate.ps1

# Windows (CMD)
python -m venv venv
venv\Scripts\activate.bat
```

**3. Instale as dependências:**

```bash
pip install -r requirements.txt
```

Isso instala: `Flask`, `numpy`, `pandas`, `plotly` e `statsmodels`.

> Para rodar os testes também é necessário o `pytest`: `pip install pytest`.

---

## Como executar

Com o terminal aberto **dentro da pasta do projeto**, execute:

```bash
python app.py
```

Em alguns sistemas (Linux/macOS) o comando pode ser `python3 app.py`.

Se tudo estiver certo, o terminal exibirá algo como:

```
 * Running on http://127.0.0.1:5000
 * Debug mode: off
```

Abra o navegador em **http://127.0.0.1:5000** (ou `http://localhost:5000`).

Para encerrar o servidor, pressione `Ctrl + C` no terminal.

---

## Como usar o sistema

### Entrando como cliente

1. Na página inicial, informe o **número da agência** e o **CPF** do cliente.
2. O sistema redireciona para o painel do cliente.

**Exemplo com dados já existentes na base:**

| Campo | Valor |
|---|---|
| Agência | `0001` |
| CPF | `100.000.016-86` |

> A busca é feita por **texto exato**. O número da agência deve ser digitado com zeros à esquerda (`0001`, não `1`) e o CPF deve seguir o mesmo formato salvo no cadastro (a base de exemplo usa o formato com pontos e traço: `000.000.000-00`). Ao cadastrar novos clientes, use sempre o mesmo padrão.

### Cadastrando um novo cliente

1. Na tela inicial, clique em **"Ainda não sou cliente (Cadastrar)"**.
2. Informe agência, nome, CPF (válido), telefone e e-mail.
3. Após o cadastro, o sistema abre o painel do novo cliente.

### Operando contas

No painel do cliente é possível:

- **Abrir conta** — escolha corrente ou poupança, número da conta e saldo inicial. Na corrente, informe também o limite de cheque especial e a tarifa mensal.
- **Depositar / Sacar** — informe um valor maior que zero.
- **Cadastrar chave PIX** — somente em contas correntes.
- **Enviar PIX** — informe a chave de destino e o valor.

Todas as operações são **salvas automaticamente** no arquivo JSON.

### Entrando como administrador

1. Na tela inicial, clique em **"Área do administrador"** (ou acesse `/adm/login`).
2. Use as credenciais padrão:

| Usuário | Senha |
|---|---|
| `admin` | `1234` |

3. No painel (`/admin`) é possível ver o dashboard geral, os gráficos do banco, navegar pelas agências e clientes e cadastrar novos clientes.

> As credenciais estão definidas diretamente no código (`app.py`, constantes `ADMIN_USUARIO` e `ADMIN_SENHA`) por se tratar de um projeto acadêmico.

---

## Rotas da aplicação

### Site do cliente

| Método | Rota | Descrição |
|---|---|---|
| GET / POST | `/` | Tela de acesso (agência + CPF) |
| GET / POST | `/clientes/novo` | Cadastro de cliente |
| GET | `/agencias/<agencia>/clientes/<cpf>` | Painel do cliente (contas, operações e gráficos) |
| GET / POST | `/agencias/<agencia>/clientes/<cpf>/contas/nova` | Abertura de conta |
| POST | `/agencias/<agencia>/clientes/<cpf>/contas/<numero>/depositar` | Depósito |
| POST | `/agencias/<agencia>/clientes/<cpf>/contas/<numero>/sacar` | Saque |
| POST | `/agencias/<agencia>/clientes/<cpf>/contas/<numero>/pix` | Cadastro de chave PIX |
| POST | `/agencias/<agencia>/clientes/<cpf>/contas/<numero>/pix/enviar` | Envio de PIX |

### Área administrativa

| Método | Rota | Descrição |
|---|---|---|
| GET / POST | `/adm/login` | Login do administrador |
| GET | `/admin` | Painel geral do banco |
| GET | `/admin/agencias/<agencia>` | Clientes e gráficos de uma agência |
| GET | `/admin/logout` | Encerra a sessão administrativa |

---

## Arquitetura e modelo de classes

A hierarquia de dados segue a estrutura real de um banco:

```
Agencia ──< Cliente ──< Conta (abstrata) ──< Transacao
                          ├── ContaPoupanca
                          └── ContaCorrente
```

| Classe | Arquivo | Responsabilidade |
|---|---|---|
| `Agencia` | `agencia.py` | Número, nome, endereço e lista de clientes |
| `Cliente` | `cliente.py` | Nome, CPF, telefone, e-mail e lista de contas |
| `Conta` *(abstrata)* | `conta.py` | Atributos comuns (número, agência, saldo, transações) e métodos abstratos `depositar` e `sacar` |
| `ContaPoupanca` | `conta.py` | Taxa de rendimento, projeção de rendimento e resgate total |
| `ContaCorrente` | `conta.py` | Cheque especial, tarifa mensal, chaves PIX e transferência PIX |
| `Transacao` | `transacao.py` | Tipo, valor e data de uma movimentação (com validação) |
| `RelatorioAgencia` | `relatorio.py` | Totais de clientes, contas e montante de uma agência |
| `RelatorioBanco` | `relatorio.py` | Totais gerais do banco |

### Conceitos de POO aplicados

- **Encapsulamento** — atributos privados/protegidos (`__clientes`, `__cpf`, `__contas`, `__chaves_pix`) com acesso via `@property` e setters.
- **Herança** — `ContaPoupanca` e `ContaCorrente` herdam de `Conta`.
- **Classe abstrata** — `Conta` usa `ABC` e `@abstractmethod` para obrigar as subclasses a implementar `depositar` e `sacar`.
- **Polimorfismo** — `depositar()` e `sacar()` se comportam de forma diferente em cada tipo de conta (ex.: a corrente permite sacar além do saldo, até o limite do cheque especial).
- **Serialização** — `to_dict()` e `from_dict()` em todas as entidades, com reconstrução da subclasse correta a partir do campo `tipo`.

### Divisão em camadas

- **Modelo**: `agencia.py`, `cliente.py`, `conta.py`, `transacao.py`
- **Persistência e utilitários**: `funcoes_auxiliares.py`
- **Análise e relatórios**: `graficos.py`, `relatorio.py`
- **Controle (rotas)**: `app.py`
- **Visão**: `templates/` e `static/`

---

## Regras de negócio

**Clientes**
- O CPF precisa ser válido (11 dígitos, não pode ser sequência repetida e os dois dígitos verificadores são conferidos).
- Não é permitido cadastrar dois clientes com o mesmo CPF na mesma agência.
- Todos os campos do cadastro são obrigatórios.

**Contas**
- O número da conta deve ser único dentro da agência.
- O saldo inicial não pode ser negativo; limite e tarifa da conta corrente também não.
- Valores de depósito, saque e PIX devem ser maiores que zero.

**Conta Poupança**
- Saque permitido apenas com saldo suficiente.
- Taxa de rendimento padrão de **1%** (`0.01`).
- Possui rendimento aplicável, projeção de juros compostos por meses e resgate total.

**Conta Corrente**
- Saque permitido até **saldo + limite de cheque especial**.
- Cobrança de tarifa mensal somente se houver saldo suficiente.
- Chaves PIX só podem ser cadastradas em contas correntes e **uma chave não pode pertencer a duas contas**.
- O PIX usa apenas o **saldo real** (não utiliza o cheque especial), não pode ser enviado para a própria conta e registra `PIX_ENVIADO` na origem e `PIX_RECEBIDO` no destino.

**Transações**

Tipos aceitos: `SAQUE`, `DEPOSITO`, `PAGAMENTO`, `PIX_RECEBIDO`, `PIX_ENVIADO`, `RENDIMENTO`, `TARIFA` e `TRANSFERENCIA`.

Nos gráficos, são consideradas **entradas**: `DEPOSITO`, `PIX_RECEBIDO` e `RENDIMENTO`; e **saídas**: `SAQUE`, `PAGAMENTO`, `PIX_ENVIADO`, `TARIFA` e `TRANSFERENCIA`.

---

## Persistência de dados

Os dados ficam no arquivo **`dados_bancarios.json`**, na raiz do projeto.

- A cada operação que altera dados (cadastro, nova conta, depósito, saque, PIX), o sistema regrava o arquivo completo.
- Se o arquivo **não existir**, o sistema inicia com uma agência padrão (`001 - Agência Exemplo`).
- O arquivo aceita uma lista de agências (formato padrão) ou um único objeto de agência. Números de agência duplicados geram erro.

**Estrutura resumida do JSON:**

```json
[
  {
    "numero": "0001",
    "nome": "Agência Centro",
    "endereco": "Avenida Brasil, 112",
    "clientes": [
      {
        "nome": "Fulano de Tal",
        "cpf": "000.000.000-00",
        "telefone": "(00) 00000-0000",
        "email": "fulano@email.com",
        "contas": [
          {
            "tipo": "ContaCorrente",
            "numero": "10020-3",
            "saldo": 1500.0,
            "agencia": "0001",
            "limiteChequeEspecial": 500.0,
            "tarifaMensal": 15.0,
            "chavesPix": ["fulano@email.com"],
            "transacoes": [
              { "tipo": "DEPOSITO", "valor": 200.0, "data": "2026-01-15" }
            ]
          },
          {
            "tipo": "ContaPoupanca",
            "numero": "10021-4",
            "saldo": 800.0,
            "agencia": "0001",
            "taxaRendimento": 0.01,
            "transacoes": []
          }
        ]
      }
    ]
  }
]
```

> **Dica:** faça uma cópia de `dados_bancarios.json` antes de testar operações, para poder restaurar a base original depois.

---

## Gráficos e análises

Os gráficos são gerados em `graficos.py` e exibidos nos painéis do **cliente**, da **agência** e do **banco** (cada um considera apenas as contas do seu escopo):

| Gráfico | Descrição | Técnica |
|---|---|---|
| **Distribuição dos saldos** | Pizza (rosca) com saldos positivos por tipo de conta | pandas + Plotly |
| **Movimentação mensal** | Barras agrupadas de entradas × saídas por mês | pandas + NumPy + Plotly |
| **Evolução do saldo** | Linha com a evolução estimada do saldo total por data | pandas + NumPy + Plotly |
| **Tendência do saldo** | Dispersão com reta de regressão linear e diagnóstico em texto (crescimento ou queda média por dia) | statsmodels (OLS) + Plotly |

Quando não há dados suficientes (sem contas, sem transações ou menos de dois dias de movimentação), o gráfico correspondente simplesmente não é exibido.

---

## Testes automatizados

Os testes ficam na pasta `test/` e usam **pytest**. Para executá-los, na raiz do projeto:

```bash
pip install pytest
pytest
```

Para ver os nomes de cada teste:

```bash
pytest -v
```

A configuração (`pytest.ini`) já aponta para a pasta `test/` e adiciona a raiz ao `PYTHONPATH`.

**Cobertura dos testes:**

- `test_agencia.py` — adição de clientes sem duplicar, serialização e persistência de várias agências.
- `test_cliente.py` — atualização de cadastro, adição/remoção de contas e serialização.
- `test_conta.py` — depósito, saque, rendimento, resgate, cheque especial, tarifa, chaves PIX, transferência PIX e serialização.

---

## Solução de problemas

| Problema | Possível causa e solução |
|---|---|
| `ModuleNotFoundError: No module named 'flask'` | As dependências não foram instaladas ou o ambiente virtual não está ativo. Rode `pip install -r requirements.txt`. |
| `python: command not found` | Tente `python3 app.py` (Linux/macOS) ou `py app.py` (Windows). |
| "Agência não encontrada" / "Cliente não encontrado" | Verifique o número da agência com zeros à esquerda (`0001`) e o formato exato do CPF salvo. |
| `Address already in use` (porta 5000 ocupada) | Feche o outro programa que usa a porta ou altere o valor de `port` na última linha de `app.py`. |
| Gráficos não aparecem | Verifique a conexão com a internet (o Plotly é carregado por CDN) e se há transações cadastradas. |
| Dados "sumiram" ou mudaram | Todas as operações gravam em `dados_bancarios.json`. Restaure a partir de uma cópia de segurança. |

---

## Créditos

Projeto desenvolvido para a disciplina de **Programação A**.

- **Autor(es):** _Ana Sophia Vieira Menezes, Teóegnis Lima Alves e Luiz Felipe Almeida Torres_
- **Professor(a):** _Kalil Araujo Bispo e Andre Yoshiaki Kashiwabara_
- **Instituição:** _Universidade Federal de Sergipe - UFS_

---
