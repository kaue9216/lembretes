import sqlite3
from datetime import datetime

# Nome do arquivo de banco de dados que será gerado localmente
DB_NAME = "lembretes.db"

def conectar():
    """Cria e retorna a conexão com o banco de dados SQLite."""
    return sqlite3.connect(DB_NAME)

def criar_tabela():
    """Cria a tabela 'lembretes' se ela ainda não existir."""
    conn = conectar()
    cursor = conn.cursor()

    # Adicionando o campo titulo na estrutura da tabela
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lembretes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            titulo TEXT NOT NULL,
            texto TEXT NOT NULL,
            status TEXT NOT NULL,
            data_criacao TIMESTAMP NOT NULL
        )
    ''')

    conn.commit()
    conn.close()

# ==========================================
#                  CRUD
# ==========================================

def criar_lembrete(titulo, texto):
    """Insere um novo lembrete no banco com status 'ativo'."""
    conn = conectar()
    cursor = conn.cursor()

    # Captura a data e hora exata do momento da criação
    data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute('''
        INSERT INTO lembretes (titulo, texto, status, data_criacao)
        VALUES (?, ?, ?, ?)
    ''', (titulo, texto, 'ativo', data_atual))

    conn.commit()
    conn.close()

def listar_lembretes():
    """Retorna todos os lembretes armazenados no banco."""
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('SELECT * FROM lembretes')
    registros = cursor.fetchall()

    conn.close()
    return registros

def deletar_lembrete(lembrete_id):
    """Apaga permanentemente um lembrete do banco de dados."""
    conn = conectar()
    cursor = conn.cursor()

    cursor.execute('''
        DELETE FROM lembretes
        WHERE id = ?
    ''', (lembrete_id,))

    conn.commit()
    conn.close()
    print(f"[-] Lembrete {lembrete_id} deletado permanentemente.")

# ==========================================
#             MENU INTERATIVO
# ==========================================

def menu_interativo():
    """Gera um menu no terminal para testar as operações do banco."""
    # Garante que a tabela existe antes de começar
    criar_tabela()

    while True:
        print("\n" + "-"*30)
        print("      MENU DE LEMBRETES")
        print("-"*30)
        print("1 - criar item")
        print("2 - deletar item")
        print("3 - ler todos os items")
        print("4 - fechar programa")

        opcao = input("\nDigite o número da opção desejada: ")

        # OPÇÃO 1: CRIAR
        if opcao == '1':
            titulo = input("Digite o título do seu lembrete: ")
            texto = input("Digite o texto do seu lembrete: ")

            # Valida se os campos não estão em branco
            if titulo.strip() and texto.strip():
                criar_lembrete(titulo, texto)
                print(f"[+] Lembrete '{titulo}' salvo com sucesso!")
            else:
                print("[!] O título e o texto não podem estar vazios.")

        # OPÇÃO 2: DELETAR
        elif opcao == '2':
            lembretes_atuais = listar_lembretes()

            if not lembretes_atuais:
                print("[!] O banco de dados está vazio. Nada para deletar.")
            else:
                print("\n--- Lembretes Existentes ---")
                for item in lembretes_atuais:
                    # Agora o item[1] é o titulo, item[2] é o texto, e assim por diante
                    print(f"ID: {item[0]} | Título: '{item[1]}' | Texto: '{item[2]}' | Status: {item[3]} | Data: {item[4]}")

                try:
                    id_alvo = int(input("\nDigite o ID do lembrete que deseja deletar: "))
                    deletar_lembrete(id_alvo)
                except ValueError:
                    print("[!] Erro: Você deve digitar um número inteiro válido para o ID.")

        # OPÇÃO 3: LER
        elif opcao == '3':
            lembretes_atuais = listar_lembretes()
            print("\n--- Todos os Registros do Banco ---")

            if not lembretes_atuais:
                print("Nenhum lembrete encontrado.")
            else:
                for item in lembretes_atuais:
                    print(f"ID: {item[0]} | Título: '{item[1]}' | Texto: '{item[2]}' | Status: {item[3]} | Data: {item[4]}")

        # OPÇÃO 4: FECHAR
        elif opcao == '4':
            print("Fechando o banco de dados. Até mais!")
            break

        # TRATAMENTO DE ERRO (Opção Inválida)
        else:
            print("[!] Opção inválida. Por favor, escolha um número de 1 a 4.")

if __name__ == '__main__':
    menu_interativo()
