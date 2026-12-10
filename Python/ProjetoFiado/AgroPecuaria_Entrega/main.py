import flet as ft
import sqlite3
from datetime import date, datetime
from contextlib import closing

from Login import verificar_login
from database import DB_PATH

VERDE = "#245C35"
FUNDO = "#F4F6F3"
VERMELHO = "#B42318"


# =========================================================
# BANCO DE DADOS
# =========================================================

def conectar():
    banco = sqlite3.connect(DB_PATH)
    banco.row_factory = sqlite3.Row
    banco.execute("PRAGMA foreign_keys = ON")
    return banco


def preparar_banco():
    with closing(conectar()) as banco:
        banco.execute("""
            CREATE TABLE IF NOT EXISTS clientes (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT NOT NULL
            )
        """)
        # Atualiza bancos antigos sem apagar os clientes já cadastrados.
        colunas_clientes = banco.execute("PRAGMA table_info(clientes)").fetchall()
        nomes_clientes = [coluna["name"] for coluna in colunas_clientes]
        if "endereco" not in nomes_clientes:
            banco.execute("ALTER TABLE clientes ADD COLUMN endereco TEXT")
        if "telefone" not in nomes_clientes:
            banco.execute("ALTER TABLE clientes ADD COLUMN telefone TEXT")

        banco.execute("""
            CREATE TABLE IF NOT EXISTS compras (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                descricao TEXT,
                valor REAL,
                data_compra TEXT,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            )
        """)
        banco.execute("""
            CREATE TABLE IF NOT EXISTS pagamentos (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                cliente_id INTEGER NOT NULL,
                valor REAL NOT NULL,
                data_pagamento TEXT NOT NULL,
                descricao TEXT,
                FOREIGN KEY (cliente_id) REFERENCES clientes(id)
            )
        """)

        colunas = banco.execute("PRAGMA table_info(compras)").fetchall()
        nomes_colunas = [coluna["name"] for coluna in colunas]
        if "data_compra" not in nomes_colunas:
            banco.execute("ALTER TABLE compras ADD COLUMN data_compra TEXT")

        banco.commit()


# =========================================================
# FUNÇÕES AUXILIARES
# =========================================================

def formatar_valor(valor):
    valor = float(valor or 0)
    return f"R$ {valor:,.2f}".replace(",", "X").replace(".", ",").replace("X", ".")


def formatar_data(valor):
    if not valor:
        return "Data não informada"
    try:
        return datetime.strptime(valor, "%Y-%m-%d").strftime("%d/%m/%Y")
    except (ValueError, TypeError):
        return str(valor)


def converter_valor(valor):
    valor = (valor or "").strip().replace("R$", "").replace(" ", "")
    if not valor:
        raise ValueError("Valor vazio")
    if "," in valor:
        valor = valor.replace(".", "").replace(",", ".")
    return float(valor)


def listar_clientes(filtro=""):
    with closing(conectar()) as banco:
        return banco.execute("""
            SELECT
                c.id,
                c.nome,
                c.endereco,
                c.telefone,
                COALESCE((
                    SELECT SUM(valor) FROM compras WHERE cliente_id = c.id
                ), 0) AS total_compras,
                COALESCE((
                    SELECT SUM(valor) FROM pagamentos WHERE cliente_id = c.id
                ), 0) AS total_pago
            FROM clientes c
            WHERE c.nome LIKE ?
            OR COALESCE(c.endereco, '') LIKE ?
            OR COALESCE(c.telefone, '') LIKE ?
            ORDER BY c.nome COLLATE NOCASE
        """, (f"%{filtro}%", f"%{filtro}%", f"%{filtro}%")).fetchall()


def buscar_cliente(cliente_id):
    clientes = listar_clientes()
    return next((cliente for cliente in clientes if cliente["id"] == cliente_id), None)


def listar_compras(cliente_id):
    with closing(conectar()) as banco:
        return banco.execute("""
            SELECT id, cliente_id, descricao, valor, data_compra
            FROM compras
            WHERE cliente_id = ?
            ORDER BY data_compra DESC, id DESC
        """, (cliente_id,)).fetchall()


def listar_pagamentos(cliente_id):
    with closing(conectar()) as banco:
        return banco.execute("""
            SELECT id, cliente_id, valor, data_pagamento, descricao
            FROM pagamentos
            WHERE cliente_id = ?
            ORDER BY data_pagamento DESC, id DESC
        """, (cliente_id,)).fetchall()


# =========================================================
# APLICAÇÃO
# =========================================================

def main(page: ft.Page):
    preparar_banco()

    page.title = "AgroPecuária"
    page.theme_mode = ft.ThemeMode.LIGHT
    page.bgcolor = FUNDO
    page.padding = 18
    page.window.width = 1150
    page.window.height = 780
    page.window.min_width = 850
    page.window.min_height = 620

    cliente_atual = {"id": None}

    def mensagem(texto):
        # No Flet 1.1.4, SnackBar é exibido com page.show_dialog().
        page.show_dialog(ft.SnackBar(content=ft.Text(texto)))

    def fechar_dialogo():
        # Fecha o diálogo que estiver no topo da pilha.
        page.pop_dialog()

    def abrir_dialogo(dialogo):
        page.show_dialog(dialogo)

    def botao_cancelar():
        return ft.TextButton("Cancelar", on_click=lambda e: fechar_dialogo())

    # -----------------------------------------------------
    # LOGIN
    # -----------------------------------------------------
    def tela_login():
        page.clean()
        usuario = ft.TextField(label="Usuário", prefix_icon=ft.Icons.PERSON, width=330, autofocus=True)
        senha = ft.TextField(label="Senha", prefix_icon=ft.Icons.LOCK, password=True,
                            can_reveal_password=True, width=330)
        aviso = ft.Text(color=VERMELHO)

        def entrar(e):
            nome = (usuario.value or "").strip()
            senha_digitada = senha.value or ""
            if not nome or not senha_digitada:
                aviso.value = "Preencha o usuário e a senha."
                page.update()
                return
            try:
                autenticado = verificar_login(nome, senha_digitada)
            except Exception as erro:
                aviso.value = f"Erro ao verificar login: {erro}"
                page.update()
                return
            if autenticado:
                tela_principal()
            else:
                aviso.value = "Usuário ou senha incorretos."
                page.update()

        page.add(
            ft.Container(
                expand=True,
                alignment=ft.Alignment.CENTER,
                content=ft.Column(
                    controls=[
                        ft.Icon(ft.Icons.AGRICULTURE, size=64, color=VERDE),
                        ft.Text("AgroPecuária", size=30, weight=ft.FontWeight.BOLD, color=VERDE),
                        ft.Text("Acesse sua conta"),
                        usuario,
                        senha,
                        ft.Button("Entrar", width=330, on_click=entrar, bgcolor=VERDE, color="white"),
                        aviso,
                    ],
                    horizontal_alignment=ft.CrossAxisAlignment.CENTER,
                    alignment=ft.MainAxisAlignment.CENTER,
                    spacing=14,
                ),
            )
        )
        page.update()

    # -----------------------------------------------------
    # DIÁLOGOS DE CADASTRO
    # -----------------------------------------------------
    def adicionar_cliente():
        nome = ft.TextField(label="Nome do cliente", autofocus=True, width=350)
        endereco = ft.TextField(label="Endereço", width=350, multiline=True, min_lines=2, max_lines=3)
        telefone = ft.TextField(label="Número de telefone", hint_text="(00) 00000-0000", width=350)

        def salvar(e):
            nome_cliente = (nome.value or "").strip()
            if not nome_cliente:
                mensagem("Informe o nome do cliente.")
                return
            with closing(conectar()) as banco:
                cursor = banco.execute(
                    "INSERT INTO clientes (nome, endereco, telefone) VALUES (?, ?, ?)",
                    (nome_cliente, (endereco.value or "").strip(), (telefone.value or "").strip()),
                )
                novo_id = cursor.lastrowid
                banco.commit()
            fechar_dialogo()
            tela_principal(novo_id)
            mensagem("Cliente cadastrado com sucesso!")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Novo cliente"),
            content=ft.Column([nome, endereco, telefone], tight=True, width=360, scroll=ft.ScrollMode.AUTO),
            actions=[botao_cancelar(), ft.Button("Salvar", on_click=salvar, bgcolor=VERDE, color="white")],
        ))

    def editar_cliente(cliente_id):
        cliente = buscar_cliente(cliente_id)
        if cliente is None:
            mensagem("Cliente não encontrado.")
            return

        nome = ft.TextField(label="Nome do cliente", value=cliente["nome"] or "", width=350)
        endereco = ft.TextField(label="Endereço", value=cliente["endereco"] or "", width=350,
                                multiline=True, min_lines=2, max_lines=3)
        telefone = ft.TextField(label="Número de telefone", value=cliente["telefone"] or "",
                                hint_text="(00) 00000-0000", width=350)

        def salvar(e):
            nome_cliente = (nome.value or "").strip()
            if not nome_cliente:
                mensagem("O nome do cliente é obrigatório.")
                return
            with closing(conectar()) as banco:
                banco.execute("""
                    UPDATE clientes
                    SET nome = ?, endereco = ?, telefone = ?
                    WHERE id = ?
                """, (nome_cliente, (endereco.value or "").strip(),
                    (telefone.value or "").strip(), cliente_id))
                banco.commit()
            fechar_dialogo()
            tela_principal(cliente_id)
            mensagem("Dados do cliente atualizados!")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Editar cliente"),
            content=ft.Column([nome, endereco, telefone], tight=True, width=360, scroll=ft.ScrollMode.AUTO),
            actions=[botao_cancelar(), ft.Button("Salvar alterações", on_click=salvar,
                                                bgcolor=VERDE, color="white")],
        ))

    def adicionar_compra(cliente_id):
        descricao = ft.TextField(label="Descrição da compra", width=350)
        valor = ft.TextField(label="Valor (ex.: 150,00)", width=350)
        data_compra = ft.TextField(label="Data (AAAA-MM-DD)", value=date.today().isoformat(), width=350)

        def salvar(e):
            try:
                valor_numero = converter_valor(valor.value)
                datetime.strptime((data_compra.value or "").strip(), "%Y-%m-%d")
                if valor_numero <= 0:
                    raise ValueError
                if not (descricao.value or "").strip():
                    mensagem("Informe a descrição da compra.")
                    return
            except (ValueError, TypeError):
                mensagem("Confira o valor e a data informados.")
                return

            with closing(conectar()) as banco:
                banco.execute("""
                    INSERT INTO compras (cliente_id, descricao, valor, data_compra)
                    VALUES (?, ?, ?, ?)
                """, (cliente_id, descricao.value.strip(), valor_numero, data_compra.value.strip()))
                banco.commit()
            fechar_dialogo()
            tela_principal(cliente_id)
            mensagem("Compra adicionada com sucesso!")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Adicionar compra"),
            content=ft.Column([descricao, valor, data_compra], tight=True, width=360),
            actions=[botao_cancelar(), ft.Button("Salvar compra", on_click=salvar, bgcolor=VERDE, color="white")],
        ))

    def adicionar_abatimento(cliente_id):
        valor = ft.TextField(label="Valor do abatimento", width=350)
        descricao = ft.TextField(label="Descrição", value="Pagamento / Abatimento", width=350)
        data_pagamento = ft.TextField(label="Data (AAAA-MM-DD)", value=date.today().isoformat(), width=350)

        def salvar(e):
            try:
                valor_numero = converter_valor(valor.value)
                datetime.strptime((data_pagamento.value or "").strip(), "%Y-%m-%d")
                if valor_numero <= 0:
                    raise ValueError
            except (ValueError, TypeError):
                mensagem("Informe um valor positivo e uma data válida.")
                return

            cliente = buscar_cliente(cliente_id)
            if cliente is None:
                mensagem("Cliente não encontrado.")
                return
            saldo = float(cliente["total_compras"]) - float(cliente["total_pago"])
            if valor_numero > saldo:
                mensagem("O abatimento não pode ser maior que o saldo devedor.")
                return

            with closing(conectar()) as banco:
                banco.execute("""
                    INSERT INTO pagamentos (cliente_id, valor, data_pagamento, descricao)
                    VALUES (?, ?, ?, ?)
                """, (cliente_id, valor_numero, data_pagamento.value.strip(),
                    (descricao.value or "").strip() or "Pagamento / Abatimento"))
                banco.commit()
            fechar_dialogo()
            tela_principal(cliente_id)
            mensagem("Abatimento registrado com sucesso!")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Registrar abatimento"),
            content=ft.Column([valor, descricao, data_pagamento], tight=True, width=360),
            actions=[botao_cancelar(), ft.Button("Confirmar", on_click=salvar, bgcolor=VERDE, color="white")],
        ))

    # -----------------------------------------------------
    # EXCLUSÕES
    # -----------------------------------------------------
    def excluir_compra(compra_id, cliente_id):
        def confirmar(e):
            with closing(conectar()) as banco:
                banco.execute("DELETE FROM compras WHERE id = ? AND cliente_id = ?", (compra_id, cliente_id))
                banco.commit()
            fechar_dialogo()
            tela_principal(cliente_id)
            mensagem("Compra removida. O saldo foi atualizado.")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir compra"),
            content=ft.Text("Deseja realmente excluir esta compra?"),
            actions=[botao_cancelar(), ft.Button("Excluir", on_click=confirmar, bgcolor=VERMELHO, color="white")],
        ))

    def excluir_cliente(cliente_id):
        def confirmar(e):
            with closing(conectar()) as banco:
                banco.execute("DELETE FROM compras WHERE cliente_id = ?", (cliente_id,))
                banco.execute("DELETE FROM pagamentos WHERE cliente_id = ?", (cliente_id,))
                banco.execute("DELETE FROM clientes WHERE id = ?", (cliente_id,))
                banco.commit()
            fechar_dialogo()
            cliente_atual["id"] = None
            tela_principal()
            mensagem("Cliente e seus registros foram excluídos.")

        abrir_dialogo(ft.AlertDialog(
            modal=True,
            title=ft.Text("Excluir cliente"),
            content=ft.Text("Todas as compras e abatimentos deste cliente também serão excluídos. Deseja continuar?"),
            actions=[botao_cancelar(), ft.Button("Excluir tudo", on_click=confirmar, bgcolor=VERMELHO, color="white")],
        ))

    # -----------------------------------------------------
    # COMPONENTES DE TELA
    # -----------------------------------------------------
    def criar_cabecalho(subtitulo):
        return ft.Row(
            controls=[
                ft.Column([
                    ft.Text("AgroPecuária", size=27, weight=ft.FontWeight.BOLD, color=VERDE),
                    ft.Text(subtitulo, color="#777777"),
                ], spacing=3),
                ft.Row([
                    ft.OutlinedButton("Pesquisar clientes", icon=ft.Icons.SEARCH,
                                    on_click=lambda e: tela_pesquisa()),
                    ft.Button("Novo cliente", icon=ft.Icons.PERSON_ADD,
                            on_click=lambda e: adicionar_cliente(), bgcolor=VERDE, color="white"),
                ], wrap=True),
            ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN, vertical_alignment=ft.CrossAxisAlignment.CENTER,
        )

    def cartao_resumo(titulo, valor, cor_fundo, cor_texto):
        return ft.Container(
            expand=True, bgcolor=cor_fundo, padding=14, border_radius=10,
            content=ft.Column([
                ft.Text(titulo),
                ft.Text(formatar_valor(valor), size=20, weight=ft.FontWeight.BOLD, color=cor_texto),
            ], spacing=6),
        )

    # -----------------------------------------------------
    # TELA DE PESQUISA DE CLIENTES
    # -----------------------------------------------------
    def tela_pesquisa():
        page.clean()
        campo_busca = ft.TextField(
            label="Pesquise por nome, endereço ou telefone",
            prefix_icon=ft.Icons.SEARCH,
            autofocus=True,
            expand=True,
        )
        resultados = ft.Column(spacing=8, scroll=ft.ScrollMode.AUTO, expand=True)
        contador = ft.Text(color="#666666")

        def atualizar_resultados(e=None):
            termo = (campo_busca.value or "").strip()
            clientes = listar_clientes(termo)
            resultados.controls.clear()
            contador.value = f"{len(clientes)} cliente(s) encontrado(s)"

            if not clientes:
                resultados.controls.append(ft.Container(
                    padding=20,
                    content=ft.Text("Nenhum cliente encontrado. Tente outro nome."),
                ))
            else:
                for cliente in clientes:
                    saldo = float(cliente["total_compras"]) - float(cliente["total_pago"])
                    resultados.controls.append(ft.Container(
                        padding=12,
                        bgcolor="#FFFFFF",
                        border_radius=9,
                        content=ft.Row([
                            ft.Column([
                                ft.Text(cliente["nome"], weight=ft.FontWeight.BOLD, size=16),
                                ft.Text(f"Telefone: {cliente['telefone'] or 'Não informado'}", size=12, color="#666666"),
                                ft.Text(f"Endereço: {cliente['endereco'] or 'Não informado'}", size=12, color="#666666"),
                                ft.Text(f"Saldo devedor: {formatar_valor(saldo)}", color="#666666"),
                            ], expand=True, spacing=4),
                            ft.Button("Abrir cliente", icon=ft.Icons.ARROW_FORWARD,
                                    on_click=lambda ev, cid=cliente["id"]: tela_principal(cid),
                                    bgcolor=VERDE, color="white"),
                        ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                    ))
            page.update()

        campo_busca.on_change = atualizar_resultados
        atualizar_resultados()

        page.add(ft.Column([
            criar_cabecalho("Pesquisa de clientes"),
            ft.Divider(),
            ft.Text("Pesquisar clientes", size=22, weight=ft.FontWeight.BOLD),
            ft.Row([campo_busca, ft.OutlinedButton("Limpar", icon=ft.Icons.CLEAR,
                                                    on_click=lambda e: limpar_busca())]),
            contador,
            ft.Container(content=resultados, expand=True),
            ft.Row([ft.OutlinedButton("Voltar para clientes", icon=ft.Icons.ARROW_BACK,
                                    on_click=lambda e: tela_principal())]),
        ], expand=True, spacing=12))

        def limpar_busca():
            campo_busca.value = ""
            atualizar_resultados()

        page.update()

    # -----------------------------------------------------
    # TELA PRINCIPAL / DETALHES DO CLIENTE
    # -----------------------------------------------------
    def tela_principal(cliente_selecionado=None):
        page.clean()
        clientes = listar_clientes()

        if cliente_selecionado is None:
            cliente_selecionado = cliente_atual["id"]
        if cliente_selecionado is None and clientes:
            cliente_selecionado = clientes[0]["id"]

        cliente = next((c for c in clientes if c["id"] == cliente_selecionado), None)
        cliente_atual["id"] = cliente["id"] if cliente else None

        lista_clientes = ft.Column(spacing=5, scroll=ft.ScrollMode.AUTO, expand=True)
        for item in clientes:
            saldo_item = float(item["total_compras"]) - float(item["total_pago"])
            lista_clientes.controls.append(ft.Container(
                padding=9,
                bgcolor="#E8F1E9" if item["id"] == cliente_selecionado else "#FFFFFF",
                border_radius=8,
                content=ft.Column([
                    ft.TextButton(item["nome"], on_click=lambda e, cid=item["id"]: tela_principal(cid)),
                    ft.Text(f"Saldo: {formatar_valor(saldo_item)}", size=12, color="#666666"),
                ], spacing=1),
            ))

        painel_clientes = ft.Container(
            width=270, padding=12, bgcolor="#FFFFFF", border_radius=12,
            content=ft.Column([
                ft.Row([
                    ft.Text("CLIENTES", weight=ft.FontWeight.BOLD, size=16),
                    ft.IconButton(ft.Icons.SEARCH, tooltip="Pesquisar clientes",
                                on_click=lambda e: tela_pesquisa()),
                ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ft.Divider(),
                lista_clientes,
            ], expand=True),
        )

        if cliente is None:
            detalhes = ft.Container(
                expand=True, alignment=ft.Alignment.CENTER,
                content=ft.Column([
                    ft.Icon(ft.Icons.PEOPLE_OUTLINE, size=55, color="#8A8A8A"),
                    ft.Text("Cadastre ou pesquise um cliente para começar."),
                    ft.Button("Novo cliente", icon=ft.Icons.PERSON_ADD,
                            on_click=lambda e: adicionar_cliente(), bgcolor=VERDE, color="white"),
                ], horizontal_alignment=ft.CrossAxisAlignment.CENTER, spacing=12),
            )
        else:
            compras = listar_compras(cliente["id"])
            pagamentos = listar_pagamentos(cliente["id"])
            total_compras = float(cliente["total_compras"])
            total_pago = float(cliente["total_pago"])
            saldo = total_compras - total_pago

            resumo = ft.Row([
                cartao_resumo("Total comprado", total_compras, "#E8F1E9", VERDE),
                cartao_resumo("Total abatido", total_pago, "#EAF0FA", "#245C8A"),
                cartao_resumo("Saldo devedor", saldo, "#FFF0E5", "#B45309"),
            ], spacing=10)

            botoes = ft.Row([
                ft.Button("Adicionar compra", icon=ft.Icons.ADD_SHOPPING_CART,
                        on_click=lambda e: adicionar_compra(cliente["id"]), bgcolor=VERDE, color="white"),
                ft.OutlinedButton("Abater valor", icon=ft.Icons.PAYMENTS,
                                on_click=lambda e: adicionar_abatimento(cliente["id"])),
                ft.OutlinedButton("Editar cliente", icon=ft.Icons.EDIT,
                                on_click=lambda e: editar_cliente(cliente["id"])),
                ft.OutlinedButton("Excluir cliente", icon=ft.Icons.DELETE,
                                on_click=lambda e: excluir_cliente(cliente["id"])),
            ], wrap=True)

            lista_compras = ft.Column(spacing=6)
            for compra in compras:
                lista_compras.controls.append(ft.Container(
                    padding=10, bgcolor="#FFFFFF", border_radius=8,
                    content=ft.Row([
                        ft.Column([
                            ft.Text(compra["descricao"] or "Compra", weight=ft.FontWeight.BOLD),
                            ft.Text(formatar_data(compra["data_compra"]), size=12, color="#777777"),
                        ], expand=True, spacing=3),
                        ft.Text(formatar_valor(compra["valor"]), weight=ft.FontWeight.BOLD),
                        ft.IconButton(ft.Icons.DELETE_OUTLINE, tooltip="Excluir compra", icon_color=VERMELHO,
                                    on_click=lambda e, cid=compra["id"]: excluir_compra(cid, cliente["id"])),
                    ], vertical_alignment=ft.CrossAxisAlignment.CENTER),
                ))
            if not compras:
                lista_compras.controls.append(ft.Text("Nenhuma compra cadastrada."))

            lista_pagamentos = ft.Column(spacing=5)
            for pagamento in pagamentos:
                lista_pagamentos.controls.append(ft.Container(
                    padding=9, bgcolor="#FFFFFF", border_radius=8,
                    content=ft.Row([
                        ft.Icon(ft.Icons.PAYMENTS, color=VERDE),
                        ft.Column([
                            ft.Text(pagamento["descricao"] or "Abatimento", weight=ft.FontWeight.BOLD),
                            ft.Text(formatar_data(pagamento["data_pagamento"]), size=12, color="#777777"),
                        ], expand=True, spacing=3),
                        ft.Text("- " + formatar_valor(pagamento["valor"]), color=VERDE,
                                weight=ft.FontWeight.BOLD),
                    ]),
                ))
            if not pagamentos:
                lista_pagamentos.controls.append(ft.Text("Nenhum abatimento registrado."))

            detalhes = ft.Column([
                ft.Text(cliente["nome"], size=25, weight=ft.FontWeight.BOLD),
                ft.Container(
                    padding=12, bgcolor="#F7F9F7", border_radius=8,
                    content=ft.Column([
                        ft.Row([ft.Icon(ft.Icons.PHONE, size=18, color=VERDE),
                                ft.Text(cliente["telefone"] or "Telefone não informado")]),
                        ft.Row([ft.Icon(ft.Icons.LOCATION_ON, size=18, color=VERDE),
                                ft.Text(cliente["endereco"] or "Endereço não informado", expand=True)]),
                    ], spacing=8),
                ),
                resumo,
                botoes,
                ft.Divider(),
                ft.Text("Histórico de compras", size=18, weight=ft.FontWeight.BOLD),
                lista_compras,
                ft.Divider(),
                ft.Text("Histórico de abatimentos", size=18, weight=ft.FontWeight.BOLD),
                lista_pagamentos,
            ], spacing=13, scroll=ft.ScrollMode.AUTO, expand=True)

        page.add(ft.Column([
            criar_cabecalho("Gerenciamento de clientes e compras"),
            ft.Divider(),
            ft.Row([
                painel_clientes,
                ft.Container(expand=True, padding=15, bgcolor="#FFFFFF", border_radius=12, content=detalhes),
            ], expand=True, vertical_alignment=ft.CrossAxisAlignment.STRETCH),
        ], expand=True, spacing=12))
        page.update()

    tela_login()


if __name__ == "__main__":
    ft.run(main)
