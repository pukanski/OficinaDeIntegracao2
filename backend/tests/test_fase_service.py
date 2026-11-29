import os

os.environ.setdefault("DATABASE_URL", "sqlite:///:memory:")
os.environ.setdefault("SECRET_KEY", "chave-de-teste")

from collections import deque

import pytest

from app.schemas.game_schema import Posicao
from app.services.fase_service import FASES, DELTAS, Fase, chegou_ao_destino, mover, obter_fase, simular


def p(x, y):
    return Posicao(x=x, y=y)


def tem_solucao(fase) -> bool:
    visitados, fila = {fase.inicio}, deque([fase.inicio])
    while fila:
        atual = fila.popleft()
        if atual == fase.destino:
            return True
        for direcao in DELTAS:
            nova = mover(fase, atual, direcao)
            if nova not in visitados:
                visitados.add(nova)
                fila.append(nova)
    return False


def test_toda_fase_tem_solucao():
    for fase in FASES:
        assert tem_solucao(fase), f"fase {fase.id} não tem solução"


def celulas_com_obstaculo(fase):
    """Todas as células ocupadas por parede, espinho ou ponta de portal."""
    portais = [celula for par in fase.portais for celula in par]
    return list(fase.obstaculos) + list(fase.armadilhas) + portais


def test_inicio_e_destino_nao_sao_obstaculos():
    for fase in FASES:
        ocupadas = celulas_com_obstaculo(fase)
        assert fase.inicio not in ocupadas
        assert fase.destino not in ocupadas


def test_obstaculos_ficam_dentro_do_grid_e_sem_sobreposicao():
    for fase in FASES:
        ocupadas = celulas_com_obstaculo(fase)
        assert len(set(ocupadas)) == len(ocupadas), f"fase {fase.id}: obstáculos sobrepostos"
        dentro = all(0 <= c.x < fase.largura and 0 <= c.y < fase.altura for c in ocupadas)
        assert dentro, f"fase {fase.id}: obstáculo fora do grid"


def test_ids_das_fases_sao_consecutivos():
    assert [f.id for f in FASES] == list(range(1, len(FASES) + 1))


def test_movimento_valido_atualiza_posicao():
    fase = obter_fase(1)
    assert mover(fase, p(0, 0), "direita") == p(1, 0)
    assert mover(fase, p(1, 1), "cima") == p(1, 0)


def test_movimento_para_fora_do_grid_e_bloqueado():  # CT12
    fase = obter_fase(1)
    assert mover(fase, p(0, 0), "esquerda") == p(0, 0)
    assert mover(fase, p(0, 0), "cima") == p(0, 0)
    assert mover(fase, p(3, 3), "direita") == p(3, 3)
    assert mover(fase, p(3, 3), "baixo") == p(3, 3)


def test_movimento_contra_obstaculo_e_bloqueado():  # CT12
    fase = obter_fase(2) 
    assert mover(fase, p(1, 0), "direita") == p(1, 0)


def test_chegada_ao_destino_conclui_a_fase():  # CT13
    fase = obter_fase(1)
    resultado = simular(fase, ["direita"] * 3 + ["baixo"] * 3)
    assert resultado.concluida
    assert resultado.posicao_final == fase.destino
    assert chegou_ao_destino(fase, resultado.posicao_final)
    assert resultado.movimentos_validos == 6


def test_sem_chegar_ao_destino_nao_conclui():
    resultado = simular(obter_fase(1), ["direita", "baixo"])
    assert not resultado.concluida
    assert resultado.posicao_final == p(1, 1)


def test_movimentos_invalidos_sao_ignorados_e_nao_contam():
    resultado = simular(obter_fase(1), ["esquerda", "cima", "direita"])
    assert resultado.posicao_final == p(1, 0)
    assert resultado.movimentos_validos == 1


def test_movimentos_depois_da_chegada_sao_descartados():
    resultado = simular(obter_fase(1), ["direita"] * 3 + ["baixo"] * 3 + ["cima", "cima"])
    assert resultado.concluida
    assert resultado.posicao_final == obter_fase(1).destino
    assert resultado.movimentos_validos == 6

SOLUCOES = {
    1: ["direita"] * 3 + ["baixo"] * 3,
    2: ["baixo"] * 3 + ["direita"] * 4 + ["baixo"],
    3: ["baixo"] * 5 + ["direita"] * 5,
    4: (
        ["direita"] * 3 + ["baixo"] * 2 + ["esquerda"] + ["baixo"] * 2 + ["esquerda"] * 2 +
        ["baixo"] * 2 + ["direita"] * 6
    ),
    5: (
        ["direita"] * 3 + ["baixo"] * 2 + ["esquerda"] + ["baixo"] * 2 + ["direita"] +
        ["baixo"] * 3 + ["esquerda"] + ["baixo"] * 2
    ),
    6: (
        ["direita"] * 3 + ["baixo"] + ["direita"] * 3 + ["baixo"] * 3 + ["esquerda"] * 2 +
        ["cima"] + ["esquerda"] * 2 + ["baixo"] + ["esquerda"] + ["baixo"] * 2 + ["esquerda"] +
        ["baixo"] * 2 + ["direita"] * 8
    ),
    7: (
        ["direita"] * 3 + ["baixo"] * 3 + ["esquerda"] * 2 + ["direita"] + ["baixo"] * 3 +
        ["esquerda"] * 2 + ["baixo"] + ["esquerda"] + ["baixo"] * 2 + ["direita"] +
        ["baixo"] * 2 + ["direita"] + ["baixo"] + ["direita"]
    ),
    8: (
        ["direita"] * 2 + ["baixo"] * 2 + ["direita"] + ["baixo"] * 4 + ["esquerda"] + ["baixo"] +
        ["esquerda"] * 2 + ["cima"] * 2 + ["direita"] + ["cima"] + ["esquerda"] + ["cima"] * 2 +
        ["direita"] * 4 + ["baixo"] * 4 + ["direita"] * 2 + ["cima"] * 2 + ["direita"] * 2 +
        ["baixo"] * 3
    ),
}


@pytest.mark.parametrize("fase_id", sorted(SOLUCOES))
def test_solucao_conhecida_conclui_cada_fase(fase_id):  # CT13
    solucao = SOLUCOES[fase_id]
    resultado = simular(obter_fase(fase_id), solucao)
    assert resultado.concluida
    assert resultado.movimentos_validos == len(solucao)


def test_toda_fase_tem_uma_solucao_conhecida():
    assert sorted(SOLUCOES) == [f.id for f in FASES]


def mini_fase(**extras):
    base = dict(id=99, titulo="teste", descricao="", largura=6, altura=1,
                inicio=p(0, 0), destino=p(5, 0), obstaculos=())
    return Fase(**{**base, **extras})


def test_espinho_devolve_ao_inicio():  # CT12
    fase = mini_fase(armadilhas=(p(2, 0),))
    assert mover(fase, p(1, 0), "direita") == p(0, 0)


def test_espinho_conta_como_movimento_valido():
    fase = mini_fase(armadilhas=(p(2, 0),))
    resultado = simular(fase, ["direita", "direita", "direita"]) 
    assert resultado.posicao_final == p(1, 0)
    assert resultado.movimentos_validos == 3
    assert not resultado.concluida


def test_espinho_colado_ao_inicio_nao_conta_movimento():
    fase = mini_fase(armadilhas=(p(1, 0),))
    resultado = simular(fase, ["direita"])
    assert resultado.posicao_final == p(0, 0)
    assert resultado.movimentos_validos == 0


def test_portal_teleporta_nos_dois_sentidos():
    fase = mini_fase(portais=((p(1, 0), p(4, 0)),))
    assert mover(fase, p(0, 0), "direita") == p(4, 0)
    assert mover(fase, p(5, 0), "esquerda") == p(1, 0)


def test_sair_do_portal_nao_dispara_de_novo():
    fase = mini_fase(portais=((p(1, 0), p(4, 0)),))
    assert mover(fase, p(4, 0), "esquerda") == p(3, 0)
    assert mover(fase, p(4, 0), "direita") == p(5, 0)


def test_parede_tem_prioridade_sobre_espinho():
    fase = mini_fase(obstaculos=(p(1, 0),), armadilhas=(p(1, 0),))
    assert mover(fase, p(0, 0), "direita") == p(0, 0)
