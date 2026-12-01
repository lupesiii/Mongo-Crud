from InquirerPy import inquirer
from InquirerPy.base.control import Choice
from rich.panel import Panel
from cli import (
    exibirErro,
    getCompra,
    getCompraUpdate,
    promptLogin,
    selecionarEnderecoEntrega,
    selecionarProduto,
)
from db.compras import (
    atualizarCompra,
    buscarCompra,
    buscarComprasPorUsuario,
    buscarTodasCompras,
)
from db.produto import buscarProdutosParaCompra
from db.transactions import cadastrarCompraTransaction, deletarCompraTransaction
from db.usuario import buscarUsuario, buscarUsuarioId, loginUsuario
from lib.inquirrerPy import verificarEmail, verificarVazio
from lib.rich import console
from models.ErroException import ErroException
from session import sessao


def menuCompras():
    while True:
        console.print(
            Panel.fit(
                "Opções Compras",
                border_style="cyan",
            )
        )

        opcao = inquirer.select(  # pyright: ignore[reportPrivateImportUsage]
            message="Escolha a ação desejada: ",
            choices=[
                Choice(1, name="Cadastrar Compra"),
                Choice(2, name="Buscar compras de um usuário"),
                Choice(3, name="Buscar todas as compras"),
                Choice(4, name="Atualizar compra"),
                Choice(5, name="Remover compra"),
                Choice(6, name="Voltar"),
            ],
        ).execute()

        match opcao:
            case 1:
                try:
                    usuarioAtual = sessao.usuarioAtual()
                    nomeProduto = (
                        inquirer.text(  # pyright: ignore[reportPrivateImportUsage]
                            message="Que produto deseja comprar: ",
                            validate=verificarVazio,
                        ).execute()
                    )
                    produtos = buscarProdutosParaCompra(nomeProduto)
                    produto = selecionarProduto(produtos)

                    enderecoEntregaId = selecionarEnderecoEntrega(usuarioAtual.enderecos)

                    compra = getCompra(
                        usuarioAtual.id, usuarioAtual.nome, produto, enderecoEntregaId
                    )
                    cadastrarCompraTransaction(compra)
                except ErroException as e:
                    exibirErro(e.mensagem)
            case 2:
                email = inquirer.text(  # pyright: ignore[reportPrivateImportUsage]
                    message="Digite o email do usuário: ", validate=verificarEmail
                ).execute()
                try:
                    usuarioId = buscarUsuarioId(email)
                    buscarComprasPorUsuario(usuarioId)
                except ErroException as e:
                    exibirErro(e.mensagem)
            case 3:
                try:
                    buscarTodasCompras()
                except ErroException as e:
                    exibirErro(e.mensagem)
            case 4:
                compraId = inquirer.text(  # pyright: ignore[reportPrivateImportUsage]
                    message="Digite o id da compra: ", validate=verificarVazio
                ).execute()

                try:
                    usuarioAtual = sessao.usuarioAtual()
                    compra = buscarCompra(compraId, False)

                    if usuarioAtual.id != compra.usuarioId:
                        raise ErroException(
                            "Você não tem permissão para atualizar essa compra"
                        )

                    compraUpdate = getCompraUpdate(compra, usuarioAtual.enderecos)
                    atualizarCompra(compraUpdate, compraId)
                except ErroException as e:
                    exibirErro(e.mensagem)
            case 5:
                compraId = inquirer.text(  # pyright: ignore[reportPrivateImportUsage]
                    message="Digite o id da compra: ", validate=verificarVazio
                ).execute()

                try:
                    usuarioAtual = sessao.usuarioAtual()
                    compra = buscarCompra(compraId, False)

                    if usuarioAtual.id != compra.usuarioId:
                        raise ErroException(
                            "Você não tem permissão para atualizar essa compra"
                        )

                    deletarCompraTransaction(compraId)
                except ErroException as e:
                    exibirErro(e.mensagem)
            case 6:
                console.clear()
                break
            case _:
                exibirErro("Opção inválida")
