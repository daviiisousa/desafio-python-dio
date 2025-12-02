from datetime import datetime
from pathlib import Path

menu = """

[d] Depositar
[s] Sacar
[e] Extrato
[u] Criar Usuário
[c] Criar Conta
[q] Sair

=> """

saldo = 0
limite = 500
extrato = ""
numero_saques = 0
LIMITE_SAQUES = 3
numero_conta = 1

ROOT_PATH = Path(__file__).parent

usuarios = []
contas = []


def log_transacao(func):
    def wrapper(*args, **kwargs):
        data_formatada = datetime.now().strftime("%d/%m/%Y")
        print(f"[LOG] {func.__name__} - {data_formatada}")
        resultado = func(*args, **kwargs)
        with open(ROOT_PATH / "log.txt", "a", encoding="utf-8") as file:
            file.write(
                f"""{data_formatada} -
                função: {func.__name__} executada com os argumentos {args} e {kwargs}
                retornou {resultado} \n"""
            )
        return resultado

    return wrapper


@log_transacao
def criar_usuario(usuarios):
    nome = input("Informe o nome completo: ")
    idade = input("Informe a idade: ")
    cpf = input("Informe o CPF (somente números): ")
    logradouro = input("Informe o logradouro: ")
    numero = input("Informe o número: ")
    bairro = input("Informe o bairro: ")
    cidade = input("Informe a cidade: ")
    estado = input("Informe a sigla do estado: ")

    for usuario in usuarios:
        if usuario["cpf"] == cpf:
            print("Já existe um usuário com esse CPF!")
            return

    novo_usuario = {
        "nome": nome,
        "idade": idade,
        "cpf": cpf,
        "endereco": f"{logradouro}, {numero} - {bairro} - {cidade}/{estado}",
    }

    usuarios.append(novo_usuario)
    print("Usuário criado com sucesso!")
    print(f"Total de usuários: {len(usuarios)}")


@log_transacao
def criar_conta(numero_conta, contas, usuarios):
    cpf = input("Informe o CPF do usuário: ")
    agencia = "0001"
    usuario = [usuario for usuario in usuarios if usuario["cpf"] == cpf]

    if not usuario:
        print(
            "Usuário não encontrado, por favor crie um usuário antes de criar uma conta."
        )
        return numero_conta

    numero_conta += 1

    nova_conta = {
        "agencia": agencia,
        "numero_conta": numero_conta,
        "usuario": usuario[0],
    }

    contas.append(nova_conta)
    print("Conta criada com sucesso!")
    print(f"Conta nº {numero_conta} criada para {usuario[0]['nome']}")

    return numero_conta


@log_transacao
def deposito(valor, /):
    if valor > 0:
        registro = f"Depósito: R$ {valor:.2f}\n"
        return valor, registro
    else:
        print("Operação falhou! O valor informado é inválido.")
        return 0, ""


@log_transacao
def saque(*, valor, saldo, limite, LIMITE_SAQUES, numero_saques):
    excedeu_saldo = valor > saldo
    excedeu_limite = valor > limite
    excedeu_saques = numero_saques >= LIMITE_SAQUES

    if excedeu_saldo:
        print("Operação falhou! Você não tem saldo suficiente.")
        return None, "", 0

    if excedeu_limite:
        print("Operação falhou! O valor do saque excede o limite.")
        return None, "", 0

    if excedeu_saques:
        print("Operação falhou! Número máximo de saques excedido.")
        return None, "", 0

    if valor <= 0:
        print("Operação falhou! O valor informado é inválido.")
        return None, "", 0

    novo_saldo = saldo - valor
    registro = f"Saque: R$ {valor:.2f}\n"
    return novo_saldo, registro, 1


@log_transacao
def extrato_conta(
    saldo,
    /,
    *,
    extrato,
):
    print("\n================ EXTRATO ================")
    print("Não foram realizadas movimentações." if not extrato else extrato)
    print(f"\nSaldo: R$ {saldo:.2f}")
    print("==========================================")


while True:

    opcao = input(menu)

    if opcao == "d":
        valor = float(input("Informe o valor do depósito: "))
        adicionou, registro = deposito(valor)
        saldo += adicionou
        extrato += registro

    elif opcao == "s":
        valor = float(input("Informe o valor do saque: "))
        novo_saldo, registro, saques_realizados = saque(
            valor=valor,
            saldo=saldo,
            limite=limite,
            LIMITE_SAQUES=LIMITE_SAQUES,
            numero_saques=numero_saques,
        )

        if novo_saldo is not None:
            saldo = novo_saldo
            extrato += registro
            numero_saques += saques_realizados

    elif opcao == "e":
        extrato_conta(saldo, extrato=extrato)

    elif opcao == "u":
        criar_usuario(usuarios)

    elif opcao == "c":
        numero_conta = criar_conta(numero_conta, contas, usuarios)

    elif opcao == "q":
        break

    else:
        print("Operação inválida, por favor selecione novamente a operação desejada.")
