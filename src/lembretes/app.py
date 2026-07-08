import toga
from toga.style.pack import COLUMN, ROW, Pack

# Importando o arquivo do banco de dados que está na mesma pasta
from . import database

class Lembretes(toga.App):
    def startup(self):
        # Garante que a tabela exista assim que o app abrir
        database.criar_tabela()

        # Caixa principal que vai segurar toda a tela
        self.main_box = toga.Box(style=Pack(direction=COLUMN, margin=10))

        # Uma caixa específica para a lista (isso facilita limpar e redesenhar)
        self.lista_box = toga.Box(style=Pack(direction=COLUMN, margin=5))

        # --- SEÇÃO DE CRIAÇÃO ---
        self.titulo_input = toga.TextInput(placeholder="Título do Lembrete")
        self.texto_input = toga.TextInput(placeholder="Conteúdo do Lembrete")
        btn_criar = toga.Button("Criar", on_press=self.criar_item)

        caixa_criacao = toga.Box(style=Pack(direction=COLUMN, margin=10))
        caixa_criacao.add(self.titulo_input)
        caixa_criacao.add(self.texto_input)
        caixa_criacao.add(btn_criar)

        # Adiciona a lista e a área de criação na tela principal
        self.main_box.add(self.lista_box)
        self.main_box.add(caixa_criacao)

        # Chama a função para ler o banco e desenhar os itens na tela
        self.atualizar_lista()

        # Renderiza a janela no sistema operacional
        self.main_window = toga.MainWindow(title=self.formal_name)
        self.main_window.content = self.main_box
        self.main_window.show()

    def atualizar_lista(self):
        """Limpa a tela e busca os dados atualizados no SQLite"""
        # Limpa os itens visuais atuais
        self.lista_box.clear()

        # Lê todos os lembretes do banco de dados
        # O banco retorna: id, titulo, texto, status, data_criacao
        lembretes_db = database.listar_lembretes()

        for lembrete in lembretes_db:
            l_id, l_titulo, l_texto, l_status, l_data = lembrete

            # Cria uma linha horizontal para cada lembrete
            linha_item = toga.Box(style=Pack(direction=ROW, margin=5))

            # Texto que aparece na tela
            texto_exibicao = f"[{l_status}] {l_titulo}: {l_texto}"
            info_label = toga.Label(texto_exibicao, style=Pack(margin_right=10))

            # Cria os botões com as funções atreladas ao ID específico
            btn_status = toga.Button(
                "Ativar/Inativar",
                on_press=self.gerar_handler_status(l_id, l_status),
                style=Pack(margin_right=5)
            )
            btn_deletar = toga.Button(
                "Deletar",
                on_press=self.gerar_handler_deletar(l_id)
            )

            # Adiciona o texto e os botões na linha
            linha_item.add(info_label)
            linha_item.add(btn_status)
            linha_item.add(btn_deletar)

            # Adiciona a linha na caixa de lista
            self.lista_box.add(linha_item)

    def criar_item(self, widget):
        """Pega o texto das caixas de entrada e salva no DB"""
        titulo = self.titulo_input.value
        texto = self.texto_input.value

        if titulo and texto:
            database.criar_lembrete(titulo, texto)
            # Limpa as caixas de texto após criar
            self.titulo_input.value = ""
            self.texto_input.value = ""
            # Pede para a interface redesenhar a lista
            self.atualizar_lista()

    # --- FUNÇÕES GERADORAS (Os "cérebros" dos botões) ---

    def gerar_handler_status(self, item_id, status_atual):
        def handler(widget):
            # Alterna a palavra do status
            novo_status = "inativo" if status_atual == "ativo" else "ativo"
            # Substitua 'atualizar_status' pelo nome exato que você usou no seu database.py
            database.atualizar_status(item_id, novo_status)
            self.atualizar_lista()
        return handler

    def gerar_handler_deletar(self, item_id):
        def handler(widget):
            # Substitua 'deletar_lembrete' pelo nome exato que você usou no seu database.py
            database.deletar_lembrete(item_id)
            self.atualizar_lista()
        return handler

def main():
    return Lembretes()
