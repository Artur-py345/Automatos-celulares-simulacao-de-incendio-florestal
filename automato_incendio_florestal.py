import random
import tkinter as tk
from tkinter import ttk


# Estados possíveis de cada célula da floresta
VAZIO = 0
ARVORE = 1
FOGO = 2
QUEIMADA = 3

CORES = {
    VAZIO: "#f3f3f3",      # espaço sem árvore
    ARVORE: "#2e8b57",     # árvore saudável
    FOGO: "#ef553b",       # árvore em chamas
    QUEIMADA: "#444444",   # árvore queimada
}


class SimulacaoIncendio:
    def __init__(self, janela):
        self.janela = janela
        self.janela.title("Autômato Celular — Incêndio Florestal")
        self.janela.resizable(False, False)

        self.linhas = 25
        self.colunas = 25
        self.tamanho_celula = 22
        self.densidade_arvores = 0.75
        self.intervalo_ms = 250

        self.matriz = []
        self.geracao = 0
        self.executando = False
        self.after_id = None

        principal = ttk.Frame(janela, padding=12)
        principal.pack()

        ttk.Label(
            principal,
            text="Simulação da propagação de incêndios florestais",
            font=("Arial", 15, "bold"),
        ).pack(pady=(0, 8))

        self.canvas = tk.Canvas(
            principal,
            width=self.colunas * self.tamanho_celula,
            height=self.linhas * self.tamanho_celula,
            bg="white",
            highlightthickness=1,
            highlightbackground="#999999",
        )
        self.canvas.pack()
        self.canvas.bind("<Button-1>", self.ao_clicar_na_floresta)

        legenda = ttk.Frame(principal)
        legenda.pack(pady=8)
        self.criar_item_legenda(legenda, "Árvore", CORES[ARVORE])
        self.criar_item_legenda(legenda, "Em chamas", CORES[FOGO])
        self.criar_item_legenda(legenda, "Queimada", CORES[QUEIMADA])
        self.criar_item_legenda(legenda, "Vazio", CORES[VAZIO])

        controles = ttk.Frame(principal)
        controles.pack(pady=4)

        ttk.Button(
            controles, text="Incendiar aleatoriamente", command=self.incendiar_aleatoriamente
        ).grid(row=0, column=0, padx=3, pady=3)
        ttk.Button(
            controles, text="Próxima geração", command=self.proxima_geracao
        ).grid(row=0, column=1, padx=3, pady=3)
        ttk.Button(controles, text="Iniciar", command=self.iniciar).grid(
            row=1, column=0, padx=3, pady=3, sticky="ew"
        )
        ttk.Button(controles, text="Pausar", command=self.pausar).grid(
            row=1, column=1, padx=3, pady=3, sticky="ew"
        )
        ttk.Button(controles, text="Nova floresta", command=self.nova_floresta).grid(
            row=1, column=2, padx=3, pady=3, sticky="ew"
        )

        self.status = ttk.Label(principal, text="Clique em uma árvore para iniciar o fogo.")
        self.status.pack(pady=(8, 0))

        ttk.Label(
            principal,
            text=(
                "Regra: uma árvore pega fogo quando possui ao menos uma árvore em chamas "
                "entre suas 8 células vizinhas."
            ),
            wraplength=560,
            justify="center",
        ).pack(pady=(5, 0))

        self.nova_floresta()

    @staticmethod
    def criar_item_legenda(frame, texto, cor):
        item = ttk.Frame(frame, padding=(5, 0))
        item.pack(side="left")
        amostra = tk.Label(item, text="  ", bg=cor, relief="solid", bd=1)
        amostra.pack(side="left", padx=(0, 4))
        ttk.Label(item, text=texto).pack(side="left")

    def nova_floresta(self):
        self.pausar()
        self.geracao = 0
        self.matriz = [
            [ARVORE if random.random() < self.densidade_arvores else VAZIO
             for _ in range(self.colunas)]
            for _ in range(self.linhas)
        ]
        self.desenhar_floresta()
        self.atualizar_status("Nova floresta criada. Clique em uma árvore ou use o incêndio aleatório.")

    def desenhar_floresta(self):
        self.canvas.delete("all")
        for linha in range(self.linhas):
            for coluna in range(self.colunas):
                x1 = coluna * self.tamanho_celula
                y1 = linha * self.tamanho_celula
                x2 = x1 + self.tamanho_celula
                y2 = y1 + self.tamanho_celula
                estado = self.matriz[linha][coluna]
                self.canvas.create_rectangle(
                    x1, y1, x2, y2,
                    fill=CORES[estado],
                    outline="#d0d0d0",
                )

    def ao_clicar_na_floresta(self, evento):
        if self.executando:
            return

        coluna = evento.x // self.tamanho_celula
        linha = evento.y // self.tamanho_celula

        if not (0 <= linha < self.linhas and 0 <= coluna < self.colunas):
            return

        if self.matriz[linha][coluna] == ARVORE:
            self.matriz[linha][coluna] = FOGO
            self.desenhar_floresta()
            self.atualizar_status("Foco de incêndio escolhido. Pressione Iniciar ou Próxima geração.")
        else:
            self.atualizar_status("Escolha uma célula verde (árvore) para iniciar o incêndio.")

    def incendiar_aleatoriamente(self):
        if self.executando:
            self.pausar()

        arvores = [
            (linha, coluna)
            for linha in range(self.linhas)
            for coluna in range(self.colunas)
            if self.matriz[linha][coluna] == ARVORE
        ]

        if not arvores:
            self.atualizar_status("Não há árvores disponíveis. Crie uma nova floresta.")
            return

        linha, coluna = random.choice(arvores)
        self.matriz[linha][coluna] = FOGO
        self.desenhar_floresta()
        self.atualizar_status("Incêndio iniciado em uma posição aleatória.")

    def contar_focos(self):
        return sum(estado == FOGO for linha in self.matriz for estado in linha)

    def proxima_geracao(self):
        if self.contar_focos() == 0:
            self.atualizar_status("Não há fogo ativo. Inicie um incêndio para continuar.")
            return False

        # A nova matriz é calculada usando somente os estados da geração atual.
        # Isso garante a atualização simultânea das células do autômato.
        nova_matriz = [linha[:] for linha in self.matriz]

        for linha in range(self.linhas):
            for coluna in range(self.colunas):
                estado_atual = self.matriz[linha][coluna]

                if estado_atual == FOGO:
                    nova_matriz[linha][coluna] = QUEIMADA

                elif estado_atual == ARVORE:
                    tem_fogo_vizinho = False

                    # Vizinhança de Moore: as 8 células ao redor.
                    for delta_linha in (-1, 0, 1):
                        for delta_coluna in (-1, 0, 1):
                            if delta_linha == 0 and delta_coluna == 0:
                                continue

                            vizinha_linha = linha + delta_linha
                            vizinha_coluna = coluna + delta_coluna

                            if 0 <= vizinha_linha < self.linhas and 0 <= vizinha_coluna < self.colunas:
                                if self.matriz[vizinha_linha][vizinha_coluna] == FOGO:
                                    tem_fogo_vizinho = True
                                    break

                        if tem_fogo_vizinho:
                            break

                    if tem_fogo_vizinho:
                        nova_matriz[linha][coluna] = FOGO

        self.matriz = nova_matriz
        self.geracao += 1
        self.desenhar_floresta()

        if self.contar_focos() == 0:
            self.atualizar_status(f"Incêndio extinto. Geração: {self.geracao}.")
            return False

        self.atualizar_status(f"Simulação em andamento — geração: {self.geracao}.")
        return True

    def iniciar(self):
        if self.executando:
            return

        if self.contar_focos() == 0:
            self.incendiar_aleatoriamente()

        if self.contar_focos() == 0:
            return

        self.executando = True
        self.executar_passo_automatico()

    def executar_passo_automatico(self):
        if not self.executando:
            return

        ainda_tem_fogo = self.proxima_geracao()
        if ainda_tem_fogo and self.executando:
            self.after_id = self.janela.after(self.intervalo_ms, self.executar_passo_automatico)
        else:
            self.executando = False
            self.after_id = None

    def pausar(self):
        self.executando = False
        if self.after_id is not None:
            self.janela.after_cancel(self.after_id)
            self.after_id = None

    def atualizar_status(self, mensagem):
        quantidade_arvores = sum(
            estado == ARVORE for linha in self.matriz for estado in linha
        )
        quantidade_fogo = self.contar_focos()
        self.status.config(
            text=f"{mensagem}  Árvores: {quantidade_arvores} | Células em chamas: {quantidade_fogo}"
        )


if __name__ == "__main__":
    raiz = tk.Tk()
    app = SimulacaoIncendio(raiz)
    raiz.mainloop()
