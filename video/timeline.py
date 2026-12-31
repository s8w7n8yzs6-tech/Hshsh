"""Linha do tempo e geometria únicas do vídeo — usadas pela imagem E pelo áudio.

Preço em "níveis": CA = 0→1, C1 = 1→2, entrada = 2, alvo = 4 (1 nível = CA + C1).
Batida: 150 BPM (0,4 s), então todos os cortes de seção caem em cima do beat.
"""
W, H, FPS, DUR = 1080, 1920, 30, 32.0
BEAT = 0.4
U = 300.0            # px de mundo por nível de preço
X0, DX = 236.0, 53.0  # x da vela 1 e distância entre velas
BOX_L, BOX_R_FINAL = 200.0, 920.0
HOLD = 31.0          # a partir daqui o quadro final fica parado

ENTRY, STOP, TARGET = 2.0, -0.12, 4.0

# (abertura, fechamento, mínima, máxima, início, fechamento_em_s)
CANDLES = [
    (0.22, 0.52, 0.00, 0.60, 3.2, 4.4),    # 1 alta  — pavio mais baixo
    (0.52, 0.37, 0.29, 0.58, 4.4, 5.2),    # 2 baixa
    (0.37, 0.78, 0.31, 1.00, 5.2, 6.4),    # 3 alta  — pavio mais alto
    (0.78, 0.54, 0.46, 0.81, 6.4, 7.2),    # 4 baixa — fecha no meio
    (0.54, 1.26, 0.49, 1.34, 12.0, 13.6),  # 5 rompe o CA (não é entrada)
    (1.26, 1.55, 1.20, 1.61, 20.0, 20.8),  # 6 alta dentro do C1
    (1.55, 1.41, 1.34, 1.59, 20.8, 21.6),  # 7 pullback, acima do CA
    (1.41, 2.17, 1.37, 2.25, 21.6, 22.4),  # 8 FECHA acima do C1 = entrada
    (2.17, 2.58, 2.10, 2.65, 28.0, 28.4),
    (2.58, 2.97, 2.51, 3.04, 28.4, 28.8),
    (2.97, 2.83, 2.76, 3.01, 28.8, 29.2),
    (2.83, 3.41, 2.78, 3.47, 29.2, 29.6),
    (3.41, 3.86, 3.35, 3.91, 29.6, 30.0),  # para antes do alvo
]


def cx(i):
    return X0 + DX * i


# texto: (chave, conteúdo, início, duração da digitação)
TYPE = {
    "title": ("FIMATHE", 0.15, 0.7),
    "sub": ("NASDAQ • M1 • 10H", 1.0, 0.9),
    "velas": ("4 VELAS", 7.2, 0.6),
    "ca": ("CA", 10.0, 0.35),
    "pavio": ("PELO PAVIO", 10.8, 0.7),
    "rompeu": ("ROMPEU O CA", 12.85, 0.45),
    "ainda": ("AINDA NÃO É ENTRADA", 14.3, 0.7),
    "c1": ("C1", 17.45, 0.35),
    "entrada": ("ENTRADA", 22.95, 0.55),
    "stop": ("STOP", 24.85, 0.6),
    "alvo": ("ALVO • 1 NÍVEL", 27.0, 0.7),
    "take": ("TAKE • 1 NÍVEL", 30.15, 0.42),
    "sala": ("SALA AO VIVO • 10H E 21H", 30.2, 0.4),
    "user": ("@thiago.cunhaff", 30.42, 0.22),
}

# traços desenhados (início, fim)
STROKES = {
    "streak": (1.7, 3.1),
    "ca": (8.0, 9.6),
    "dash": (9.8, 10.6),
    "ca_arrow": (10.35, 10.85),
    "c1": (16.0, 17.4),
    "br_ca": (17.7, 18.1),
    "br_lift": (18.3, 18.9),
    "entry": (22.4, 22.8),
    "entry_arrow": (23.4, 23.8),
    "stop": (24.3, 24.8),
    "green": (25.5, 26.6),
    "br_target": (26.0, 26.9),
    "target": (26.6, 27.0),
}
T_CROSS = 12.8    # vela 5 atravessa o topo do CA
T_X = 15.1       # pulso do X vermelho
T_MARK = 23.75     # marcador branco de entrada
T_TAKE = 30.0
