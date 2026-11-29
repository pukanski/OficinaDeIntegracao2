const DELTAS = {
  cima: [0, -1],
  baixo: [0, 1],
  esquerda: [-1, 0],
  direita: [1, 0],
};

const mesma = (a, b) => a.x === b.x && a.y === b.y;

function destinoDaCelula(fase, alvo) {
  if ((fase.armadilhas ?? []).some((a) => mesma(a, alvo))) return { ...fase.inicio };
  for (const [pontaA, pontaB] of fase.portais ?? []) {
    if (mesma(alvo, pontaA)) return { ...pontaB };
    if (mesma(alvo, pontaB)) return { ...pontaA };
  }
  return alvo;
}

export function mover(fase, posicao, direcao) {
  const [dx, dy] = DELTAS[direcao];
  const alvo = { x: posicao.x + dx, y: posicao.y + dy };
  const dentro = alvo.x >= 0 && alvo.x < fase.largura && alvo.y >= 0 && alvo.y < fase.altura;
  const bloqueado = fase.obstaculos.some((o) => mesma(o, alvo));
  if (!dentro || bloqueado) return posicao;

  const nova = destinoDaCelula(fase, alvo);
  return mesma(nova, posicao) ? posicao : nova;
}

export const chegou = (fase, posicao) =>
  posicao.x === fase.destino.x && posicao.y === fase.destino.y;
