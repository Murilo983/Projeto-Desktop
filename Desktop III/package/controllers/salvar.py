import sqlite3
import time
from package.herois import Espadachim, Mago, Arqueiro
from package.inventario import PocaoCura, Bomba

class Database:
    def __init__(self, nome_banco="package/controllers/db/salvar.db"):
        self.conexao = sqlite3.connect(nome_banco)
        self.cursor = self.conexao.cursor()
        self.criar_tabela()

    def criar_tabela(self):
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS heroi (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome TEXT,
                classe TEXT,
                vida REAL,
                ataque REAL,
                defesa REAL,
                magia REAL,
                resistencia REAL,
                ouro REAL
            )
        ''')

        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS inventario (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                nome_item TEXT
            )
        ''')

        self.conexao.commit()

    def salvar_jogo(self, heroi):
        classe = type(heroi).__name__

        self.cursor.execute("DELETE FROM heroi")
        self.cursor.execute("DELETE FROM inventario")

        self.cursor.execute('''
            INSERT INTO heroi (nome, classe, vida, ataque, defesa, magia, resistencia, ouro)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (heroi.nome, classe, heroi.vida, heroi.ataque, heroi.defesa, heroi.magia, heroi.resistencia, heroi.ouro))

        for item in heroi.inventario.obter_itens():
            self.cursor.execute('''
                INSERT INTO inventario (nome_item) VALUES (?)
                ''', (item.nome,))

        self.conexao.commit()
        msg = "..."
        print("Salvando progresso", end='')
        for x in msg:
            print(x, end='')
            time.sleep(0.5)
        print("\nProgresso salvo com sucesso.")

    def carregar_jogo(self):
        self.cursor.execute("SELECT nome, classe, vida, ataque, defesa, magia, resistencia, ouro FROM heroi")
        dados = self.cursor.fetchone()

        if not dados:
            return None

        nome, classe, vida, ataque, defesa, magia, resistencia, ouro = dados

        if classe == "Espadachim":
            heroi = Espadachim(nome)
        elif classe == "Mago":
            heroi = Mago(nome)
        elif classe == "Arqueiro":
            heroi = Arqueiro(nome)
        else:
            heroi = Espadachim(nome)

        heroi._vida = vida
        heroi._ataque = ataque
        heroi._defesa = defesa
        heroi._magia = magia
        heroi._resistencia = resistencia
        heroi.ouro = ouro

        heroi.inventario._itens.clear()
        self.cursor.execute("SELECT nome_item FROM inventario")
        itens_salvos = self.cursor.fetchall()

        for (nome_item,) in itens_salvos:
            if nome_item == "Poção de Cura":
                heroi.inventario.adicionar_item(PocaoCura())
            elif nome_item == "Bomba":
                heroi.inventario.adicionar_item(Bomba())

        return heroi

    def fechar(self):
        self.conexao.close()