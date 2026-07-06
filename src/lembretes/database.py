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

    # Criando os 4 campos solicitados: id, texto, status, data_criacao
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS lembretes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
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

def criar_lembrete(texto):
    """Insere um novo lembrete no banco com status 'ativo'."""
    conn = conectar()
    cursor = conn.cursor()

    # Captura a data e hora exata do momento da criação
    data_atual = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

    cursor.execute('''
        INSERT INTO lembretes (texto, status, data_criacao)
        VALUES (?, ?, ?)
    ''', (texto, 'ativo', data_atual))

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
            texto = input("Digite o texto do seu lembrete: ")
            if texto.strip():
                criar_lembrete(texto)
                print(f"[+] Lembrete '{texto}' salvo com sucesso!")
            else:
                print("[!] O texto não pode estar vazio.")

        # OPÇÃO 2: DELETAR
        elif opcao == '2':
            lembretes_atuais = listar_lembretes()

            if not lembretes_atuais:
                print("[!] O banco de dados está vazio. Nada para deletar.")
            else:
                print("\n--- Lembretes Existentes ---")
                for item in lembretes_atuais:
                    print(f"ID: {item[0]} | Texto: '{item[1]}' | Status: {item[2]} | Data: {item[3]}")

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
                    print(f"ID: {item[0]} | Texto: '{item[1]}' | Status: {item[2]} | Data: {item[3]}")

        # OPÇÃO 4: FECHAR
        elif opcao == '4':
            print("Fechando o banco de dados. Até mais!")
            break

        # TRATAMENTO DE ERRO (Opção Inválida)
        else:
            print("[!] Opção inválida. Por favor, escolha um número de 1 a 4.")

if __name__ == '__main__':
    menu_interativo()
