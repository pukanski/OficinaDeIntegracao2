"""Definição das fases e regras do jogo. Sem acesso a banco: lógica pura e testável."""
from dataclasses import dataclass

from app.schemas.game_schema import Direcao, Posicao


@dataclass(frozen=True)
class Fase:
    id: int
    titulo: str
    descricao: str
    largura: int
    altura: int
    inicio: Posicao
    destino: Posicao
    obstaculos: tuple[Posicao, ...]
    armadilhas: tuple[Posicao, ...] = ()  # espinhos: pisar neles leva de volta ao início
    portais: tuple[tuple[Posicao, Posicao], ...] = ()  # pares: pisar numa ponta leva à outra


def _p(x: int, y: int) -> Posicao:
    return Posicao(x=x, y=y)


# y cresce para baixo (y=0 é a linha de cima), igual ao grid do front-end.
FASES: tuple[Fase, ...] = (
    Fase(
        id=1,
        titulo="Primeiros passos",
        descricao="Leve o robô até a bandeira usando as setas.",
        largura=4, altura=4,
        inicio=_p(0, 0), destino=_p(3, 3),
        obstaculos=(),
    ),
    Fase(
        id=2,
        titulo="Desvie da parede",
        descricao="Há uma parede de pedras no caminho. Encontre a passagem.",
        largura=5, altura=5,
        inicio=_p(0, 0), destino=_p(4, 4),
        obstaculos=(_p(2, 0), _p(2, 1), _p(2, 2)),
    ),
    Fase(
        id=3,
        titulo="Labirinto",
        descricao="Planeje o caminho antes de se mover: há mais de um jeito de chegar.",
        largura=6, altura=6,
        inicio=_p(0, 0), destino=_p(5, 5),
        obstaculos=(_p(1, 0), _p(1, 1), _p(1, 2), _p(3, 1), _p(3, 2), _p(3, 3), _p(3, 4)),
    ),
    # Fases 4 a 8: espinhos (^) devolvem ao início; portais (A/B) teleportam para a outra ponta.
    # S . . . ^ . .
    # . # # . # # .
    # ^ . . . ^ . .
    # # # . # # # .
    # . . . ^ . . .
    # . # # # # . #
    # . . . . . . F
    Fase(
        id=4,
        titulo="Cuidado com os espinhos",
        descricao="Pisar num espinho te devolve ao início. Descubra o caminho seguro.",
        largura=7, altura=7,
        inicio=_p(0, 0), destino=_p(6, 6),
        obstaculos=(_p(1, 1), _p(2, 1), _p(4, 1), _p(5, 1), _p(0, 3), _p(1, 3), _p(3, 3), _p(4, 3), _p(5, 3), _p(1, 5), _p(2, 5), _p(3, 5), _p(4, 5), _p(6, 5),),
        armadilhas=(_p(4, 0), _p(0, 2), _p(4, 2), _p(3, 4),),
        portais=(),
    ),
    # S . . . # . . .
    # . # # . # . # .
    # . ^ . . # . # .
    # # # . # # . . .
    # . . . . # . # #
    # . # # . # . . A
    # . . ^ . # # # .
    # . # A . # . . F
    Fase(
        id=5,
        titulo="Portais",
        descricao="Entre num portal e você reaparece no outro. Às vezes é o único caminho.",
        largura=8, altura=8,
        inicio=_p(0, 0), destino=_p(7, 7),
        obstaculos=(_p(4, 0), _p(1, 1), _p(2, 1), _p(4, 1), _p(6, 1), _p(4, 2), _p(6, 2), _p(0, 3), _p(1, 3), _p(3, 3), _p(4, 3), _p(4, 4), _p(6, 4), _p(7, 4), _p(1, 5), _p(2, 5), _p(4, 5), _p(4, 6), _p(5, 6), _p(6, 6), _p(1, 7), _p(4, 7),),
        armadilhas=(_p(1, 2), _p(2, 6),),
        portais=((_p(7, 5), _p(2, 7)),),
    ),
    # S . . . . ^ . . .
    # . . ^ . . . . . .
    # # # # # # # . # #
    # . . . . . ^ . . .
    # . . . ^ . . . . .
    # # . # # # # # # #
    # . . ^ . . . . . .
    # . ^ . . . . . . .
    # . . . . . . . . F
    Fase(
        id=6,
        titulo="Zigue-zague",
        descricao="Siga o corredor e desvie dos espinhos no caminho.",
        largura=9, altura=9,
        inicio=_p(0, 0), destino=_p(8, 8),
        obstaculos=(_p(0, 2), _p(1, 2), _p(2, 2), _p(3, 2), _p(4, 2), _p(5, 2), _p(7, 2), _p(8, 2), _p(0, 5), _p(2, 5), _p(3, 5), _p(4, 5), _p(5, 5), _p(6, 5), _p(7, 5), _p(8, 5),),
        armadilhas=(_p(5, 0), _p(2, 1), _p(5, 3), _p(3, 4), _p(2, 6), _p(1, 7),),
        portais=(),
    ),
    # S . . . . # . . A .
    # . # # . # # . # # .
    # ^ . # . . # ^ . # .
    # # A . . # # # . . .
    # . . # # . # . . # .
    # . # . . . # . # ^ B
    # . . . # B # . . . #
    # # . # . . # # . # .
    # . . . . # # . . . .
    # . # . # . # . # . F
    Fase(
        id=7,
        titulo="Dois portais",
        descricao="Nem todo portal leva para onde você quer. Escolha com cuidado.",
        largura=10, altura=10,
        inicio=_p(0, 0), destino=_p(9, 9),
        obstaculos=(_p(5, 0), _p(1, 1), _p(2, 1), _p(4, 1), _p(5, 1), _p(7, 1), _p(8, 1), _p(2, 2), _p(5, 2), _p(8, 2), _p(0, 3), _p(4, 3), _p(5, 3), _p(6, 3), _p(2, 4), _p(3, 4), _p(5, 4), _p(8, 4), _p(1, 5), _p(5, 5), _p(7, 5), _p(3, 6), _p(5, 6), _p(9, 6), _p(0, 7), _p(2, 7), _p(5, 7), _p(6, 7), _p(8, 7), _p(4, 8), _p(5, 8), _p(1, 9), _p(3, 9), _p(5, 9), _p(7, 9),),
        armadilhas=(_p(0, 2), _p(6, 2), _p(8, 5),),
        portais=((_p(8, 0), _p(1, 3)), (_p(9, 5), _p(4, 6)),),
    ),
    # S . . . # . . # . .
    # . # . # # # . # . #
    # . # . . # . . . . .
    # . ^ # . # . # # # .
    # # A ^ . # . A . # B
    # . . # . # # # # # #
    # . # . . # B # . . .
    # . . . # # . # . # .
    # # . # . # . . . # .
    # . . . . # # . ^ . F
    Fase(
        id=8,
        titulo="Desafio final",
        descricao="Espinhos guardam a entrada dos portais. Planeje antes de se mover.",
        largura=10, altura=10,
        inicio=_p(0, 0), destino=_p(9, 9),
        obstaculos=(_p(4, 0), _p(7, 0), _p(1, 1), _p(3, 1), _p(4, 1), _p(5, 1), _p(7, 1), _p(9, 1), _p(1, 2), _p(4, 2), _p(2, 3), _p(4, 3), _p(6, 3), _p(7, 3), _p(8, 3), _p(0, 4), _p(4, 4), _p(8, 4), _p(2, 5), _p(4, 5), _p(5, 5), _p(6, 5), _p(7, 5), _p(8, 5), _p(9, 5), _p(1, 6), _p(4, 6), _p(6, 6), _p(3, 7), _p(4, 7), _p(6, 7), _p(8, 7), _p(0, 8), _p(2, 8), _p(4, 8), _p(8, 8), _p(4, 9), _p(5, 9),),
        armadilhas=(_p(1, 3), _p(2, 4), _p(7, 9),),
        portais=((_p(1, 4), _p(6, 4)), (_p(9, 4), _p(5, 6)),),
    ),
)

DELTAS: dict[str, tuple[int, int]] = {
    "cima": (0, -1),
    "baixo": (0, 1),
    "esquerda": (-1, 0),
    "direita": (1, 0),
}


def obter_fase(fase_id: int) -> Fase | None:
    return next((f for f in FASES if f.id == fase_id), None)


def mover(fase: Fase, posicao: Posicao, direcao: Direcao) -> Posicao:
    """Retorna a nova posição, ou a mesma se o movimento for inválido (fora do grid ou parede).

    Ordem das regras (o front-end, em movimentos.js, segue a mesma):
      1. fora do grid ou parede -> movimento ignorado;
      2. espinho                -> volta para o início da fase;
      3. portal                 -> aparece na outra ponta do par;
      4. caso contrário         -> avança para a célula.
    """
    dx, dy = DELTAS[direcao]
    x, y = posicao.x + dx, posicao.y + dy
    dentro = 0 <= x < fase.largura and 0 <= y < fase.altura
    alvo = _p(x, y)
    if not dentro or alvo in fase.obstaculos:
        return posicao
    if alvo in fase.armadilhas:
        return fase.inicio
    for ponta_a, ponta_b in fase.portais:
        if alvo == ponta_a:
            return ponta_b
        if alvo == ponta_b:
            return ponta_a
    return alvo


def chegou_ao_destino(fase: Fase, posicao: Posicao) -> bool:
    return posicao == fase.destino


@dataclass(frozen=True)
class ResultadoSimulacao:
    posicao_final: Posicao
    concluida: bool
    movimentos_validos: int


def simular(fase: Fase, movimentos: list[Direcao]) -> ResultadoSimulacao:
    """Reproduz os movimentos a partir do início. Movimentos inválidos são ignorados.
    A fase é concluída assim que o destino é alcançado; o que sobrar da lista é descartado."""
    posicao = fase.inicio
    validos = 0
    for direcao in movimentos:
        nova = mover(fase, posicao, direcao)
        if nova == posicao:
            continue
        posicao = nova
        validos += 1
        if chegou_ao_destino(fase, posicao):
            return ResultadoSimulacao(posicao, True, validos)
    return ResultadoSimulacao(posicao, False, validos)