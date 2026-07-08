import toga
from toga.style.pack import COLUMN, ROW, Pack
from . import database

class Lembretes(toga.App):
    def startup(self):
        # Garante que a tabela exista
        database.criar_tabela()

        # Janela principal do aplicativo
        self.main_window = toga.MainWindow(title=self.formal_name)

        # 1. Construímos todas as telas invisíveis na memória primeiro
        self.construir_tela_principal()
        self.construir_tela_criacao()
        self.construir_tela_edicao()

        # 2. Definimos qual tela aparece primeiro
        self.mostrar_tela_principal(None)
        self.main_window.show()

    # --- CONSTRUÇÃO DAS TELAS ---

    def construir_tela_principal(self):
        self.tela_principal = toga.Box(style=Pack(direction=COLUMN, margin=10))
        self.lista_box = toga.Box(style=Pack(direction=COLUMN, margin=5))

        btn_nova_tela = toga.Button(
            "Criar Item",
            on_press=self.mostrar_tela_criacao,
            style=Pack(margin_bottom=10)
        )

        self.tela_principal.add(btn_nova_tela)
        self.tela_principal.add(self.lista_box)

    def construir_tela_criacao(self):
        self.tela_criacao = toga.Box(style=Pack(direction=COLUMN, margin=10))

        self.titulo_input_criacao = toga.TextInput(placeholder="Título do Lembrete")
        self.texto_input_criacao = toga.TextInput(placeholder="Conteúdo do Lembrete")

        btn_criar = toga.Button("Criar", on_press=self.acao_criar_item)
        btn_voltar = toga.Button("Voltar", on_press=self.mostrar_tela_principal)

        self.tela_criacao.add(self.titulo_input_criacao)
        self.tela_criacao.add(self.texto_input_criacao)
        self.tela_criacao.add(btn_criar)
        self.tela_criacao.add(btn_voltar)

    def construir_tela_edicao(self):
        self.tela_edicao = toga.Box(style=Pack(direction=COLUMN, margin=10))

        # Variáveis de estado para lembrar quem estamos editando
        self.id_edicao_atual = None
        self.status_edicao_atual = None

        self.titulo_input_edicao = toga.TextInput(placeholder="Título do Lembrete")
        self.texto_input_edicao = toga.TextInput(placeholder="Conteúdo do Lembrete")

        self.btn_status_edicao = toga.Button("Alterar Status", on_press=self.acao_alternar_status_edicao, style=Pack(margin_bottom=5, margin_top=5))

        # O novo botão de deletar agora mora aqui
        btn_deletar = toga.Button("Deletar Lembrete", on_press=self.acao_deletar_edicao, style=Pack(margin_bottom=5))

        # O botão "Voltar" aqui também funciona como "Salvar"
        btn_voltar = toga.Button("Salvar e Voltar", on_press=self.acao_salvar_e_voltar_edicao)

        self.tela_edicao.add(self.titulo_input_edicao)
        self.tela_edicao.add(self.texto_input_edicao)
        self.tela_edicao.add(self.btn_status_edicao)
        self.tela_edicao.add(btn_deletar)
        self.tela_edicao.add(btn_voltar)

    # --- MOTORES DE NAVEGAÇÃO ---

    def mostrar_tela_principal(self, widget):
        """Atualiza a lista do DB e joga a tela principal na janela"""
        self.atualizar_lista()
        self.main_window.content = self.tela_principal

    def mostrar_tela_criacao(self, widget):
        """Limpa as caixas de texto e joga a tela de criação na janela"""
        self.titulo_input_criacao.value = ""
        self.texto_input_criacao.value = ""
        self.main_window.content = self.tela_criacao

    def mostrar_tela_edicao(self, l_id, l_titulo, l_texto, l_status):
        """Puxa os dados do banco, preenche as caixas e mostra a tela de edição"""
        def handler(widget):
            # Guardamos o ID e o status na memória da classe
            self.id_edicao_atual = l_id
            self.status_edicao_atual = l_status

            # Preenchemos as caixas de texto
            self.titulo_input_edicao.value = l_titulo
            self.texto_input_edicao.value = l_texto

            self.btn_status_edicao.text = f"Status atual: {l_status} (clique para alternar)"

            self.main_window.content = self.tela_edicao
        return handler

    # --- LÓGICA DE BANCO DE DADOS E LISTAGEM ---

    def atualizar_lista(self):
        self.lista_box.clear()

        lembretes_db = database.listar_lembretes()

        for lembrete in lembretes_db:
            l_id, l_titulo, l_texto, l_status, l_data = lembrete

            linha_item = toga.Box(style=Pack(direction=ROW, margin=5))
            texto_exibicao = f"[{l_status}] {l_titulo}"

            # Agora a linha principal é composta apenas por este botão
            btn_editar = toga.Button(
                texto_exibicao,
                on_press=self.mostrar_tela_edicao(l_id, l_titulo, l_texto, l_status),
                style=Pack(flex=1) # O botão agora se estica para preencher o espaço!
            )

            linha_item.add(btn_editar)
            self.lista_box.add(linha_item)

    def acao_criar_item(self, widget):
        titulo = self.titulo_input_criacao.value
        texto = self.texto_input_criacao.value
        if titulo and texto:
            database.criar_lembrete(titulo, texto)
            self.mostrar_tela_principal(None)

    def acao_salvar_e_voltar_edicao(self, widget):
        titulo = self.titulo_input_edicao.value
        texto = self.texto_input_edicao.value

        if titulo and texto and self.id_edicao_atual is not None:
            database.atualizar_lembrete(self.id_edicao_atual, titulo, texto)

        self.mostrar_tela_principal(None)

    def acao_alternar_status_edicao(self, widget):
        """Alterna o status do item sem sair da tela de edição"""
        if self.id_edicao_atual is not None:
            novo_status = "inativo" if self.status_edicao_atual == "ativo" else "ativo"
            database.atualizar_status(self.id_edicao_atual, novo_status)
            self.status_edicao_atual = novo_status
            self.btn_status_edicao.text = f"Status atual: {novo_status} (clique para alternar)"

    def acao_deletar_edicao(self, widget):
        """Deleta o item que está aberto na tela de edição e volta para a tela principal"""
        if self.id_edicao_atual is not None:
            database.deletar_lembrete(self.id_edicao_atual)
            # Como o item não existe mais, não precisamos salvar, apenas voltar
            self.mostrar_tela_principal(None)

def main():
    return Lembretes()
