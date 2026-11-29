const mesmaCelula = (a, b) => a.x === b.x && a.y === b.y;

export function renderizarGrid(container, fase, posicao) {
  container.replaceChildren();
  container.style.gridTemplateColumns = `repeat(${fase.largura}, 1fr)`;
  container.style.setProperty("--colunas", String(fase.largura));

  const armadilhas = fase.armadilhas ?? [];
  const portais = fase.portais ?? [];

  for (let y = 0; y < fase.altura; y++) {
    for (let x = 0; x < fase.largura; x++) {
      const celula = { x, y };
      const ehPersonagem = mesmaCelula(celula, posicao);
      const ehDestino = mesmaCelula(celula, fase.destino);
      const ehObstaculo = fase.obstaculos.some((o) => mesmaCelula(o, celula));
      const ehArmadilha = armadilhas.some((a) => mesmaCelula(a, celula));
      const indicePortal = portais.findIndex((par) => par.some((ponta) => mesmaCelula(ponta, celula)));

      const div = document.createElement("div");
      div.className = "celula";
      div.dataset.testid = ehPersonagem ? "personagem" : `celula-${x}-${y}`;

      if (ehObstaculo) { div.classList.add("obstaculo"); div.textContent = "🪨"; }
      if (ehArmadilha) {
        div.classList.add("armadilha");
        div.textContent = "🌵";
        div.title = "Espinho: volta ao início";
      }
      if (indicePortal >= 0) {
        const letra = String.fromCharCode(65 + indicePortal);
        div.classList.add("portal", `portal-${indicePortal % 4}`);
        div.dataset.par = letra;
        div.textContent = "🌀";
        div.title = `Portal ${letra}: leva à outra ponta`;
      }
      if (ehDestino) { div.classList.add("destino"); div.textContent = "🏁"; }
      if (ehPersonagem) { div.classList.add("personagem"); div.textContent = "🤖"; }

      container.appendChild(div);
    }
  }
}
