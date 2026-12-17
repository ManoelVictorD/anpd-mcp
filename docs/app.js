/* anpd-mcp — playground da demo (Pages).
   Roda 100% no navegador, sobre docs/data/snapshot.json — o mesmo snapshot
   que o servidor MCP usa. Sem dependências externas, sem console.log.
   A saída é montada com DOM (textContent), nunca com innerHTML de dado
   externo — o dado do snapshot nunca vira HTML executável. */
(function () {
  "use strict";

  var FERRAMENTAS = [
    { nome: "anpd_buscar", desc: "Busca textual no snapshot (título, resumo, agente, temas).", tag: "busca" },
    { nome: "anpd_listar_sancoes", desc: "Decisões sancionadoras da ANPD, com filtros por ano, setor e multa.", tag: "sanções" },
    { nome: "anpd_consultar_dosimetria", desc: "Estimativa educativa da multa pela Res. CD/ANPD nº 4/2023 (leve/média/grave, agravantes, cessação, teto).", tag: "dosimetria" },
    { nome: "anpd_listar_consultas_publicas", desc: "Consultas públicas da ANPD — inclui a CP 03/2026 da dosimetria.", tag: "consultas" },
    { nome: "anpd_listar_guias", desc: "Guias e orientações publicadas pela ANPD (ex.: Guia de Transparência, 25/11/2026).", tag: "guias" },
    { nome: "anpd_estatisticas_incidentes", desc: "Estatísticas de incidentes comunicados (art. 48): 971 avisos em 2026 contra 395 em 2025.", tag: "estatísticas" },
    { nome: "anpd_prazo_incidente", desc: "Prazo do art. 48: 3 dias úteis para comunicar, 20 dias úteis para o relatório completo.", tag: "prazos" },
    { nome: "anpd_temas_prioritarios", desc: "Mapa de Temas Prioritários 2026–2027 (Res. CD/ANPD nº 30/2025).", tag: "temas" },
    { nome: "anpd_snapshot_info", desc: "Versão, fontes e diff do snapshot de dados da ANPD.", tag: "versão" }
  ];

  var FERIADOS = {
    "2026-01-01": 1, "2026-02-16": 1, "2026-02-17": 1, "2026-04-03": 1,
    "2026-04-21": 1, "2026-05-01": 1, "2026-06-04": 1, "2026-09-07": 1,
    "2026-10-12": 1, "2026-11-02": 1, "2026-11-15": 1, "2026-11-20": 1,
    "2026-12-25": 1,
    "2027-01-01": 1, "2027-02-08": 1, "2027-02-09": 1, "2027-03-26": 1,
    "2027-04-21": 1, "2027-05-01": 1, "2027-06-03": 1, "2027-09-07": 1,
    "2027-10-12": 1, "2027-11-02": 1, "2027-11-15": 1, "2027-11-20": 1,
    "2027-12-25": 1
  };

  var snapshot = null;
  var resultadoEl = document.getElementById("resultado");

  function el(tag, texto, classe) {
    var n = document.createElement(tag);
    if (texto !== undefined && texto !== null) n.textContent = texto;
    if (classe) n.className = classe;
    return n;
  }

  function limparResultado() {
    while (resultadoEl.firstChild) resultadoEl.removeChild(resultadoEl.firstChild);
  }

  function mostrarAviso(texto) {
    var p = el("p", texto, "aviso");
    resultadoEl.appendChild(p);
  }

  function mostrarFonte(registro) {
    var p = el("p", "", "fonte");
    p.appendChild(document.createTextNode("Fonte: "));
    var a = document.createElement("a");
    a.href = registro.fonte_url;
    a.rel = "noopener";
    a.textContent = registro.fonte_nome;
    p.appendChild(a);
    p.appendChild(document.createTextNode(" · Data: " + (registro.data || registro.data_inicio || "—") +
      (registro.data_aproximada ? " (aproximada — só o mês é conhecido)" : "") +
      " · Versão do snapshot: " + registro.versao));
    return p;
  }

  function mostrarRegistro(registro) {
    var bloco = document.createElement("div");
    bloco.appendChild(el("h3", registro.titulo));
    bloco.appendChild(mostrarFonte(registro));
    bloco.appendChild(el("p", registro.resumo));
    if (registro.valor_multa_brl) {
      var valor = el("p", "", "");
      valor.appendChild(document.createTextNode("Multa: "));
      var forte = el("strong", "R$ " + Number(registro.valor_multa_brl).toLocaleString("pt-BR", { minimumFractionDigits: 2 }));
      valor.appendChild(forte);
      bloco.appendChild(valor);
    }
    if (registro.infracoes && registro.infracoes.length) {
      bloco.appendChild(el("p", "Infrações: " + registro.infracoes.join("; ")));
    }
    if (registro.metricas) {
      var tabela = document.createElement("table");
      Object.keys(registro.metricas).forEach(function (chave) {
        var tr = document.createElement("tr");
        tr.appendChild(el("th", chave.replace(/_/g, " ")));
        tr.appendChild(el("td", String(registro.metricas[chave])));
        tabela.appendChild(tr);
      });
      bloco.appendChild(tabela);
    }
    return bloco;
  }

  function somarDiasUteis(dataISO, dias) {
    var partes = dataISO.split("-");
    var data = new Date(Number(partes[0]), Number(partes[1]) - 1, Number(partes[2]));
    var restantes = dias;
    while (restantes > 0) {
      data.setDate(data.getDate() + 1);
      var dia = data.getDay();
      if (dia === 0 || dia === 6) continue;
      var iso = data.toISOString().slice(0, 10);
      if (FERIADOS[iso]) continue;
      restantes -= 1;
    }
    return data.toISOString().slice(0, 10);
  }

  function formatarData(iso) {
    var partes = iso.split("-");
    return partes[2] + "/" + partes[1] + "/" + partes[0];
  }

  function buscar() {
    var termo = document.getElementById("busca").value.trim().toLowerCase();
    limparResultado();
    if (!termo) {
      resultadoEl.appendChild(el("p", "Digite um termo para buscar.", "resultado-vazio"));
      return;
    }
    var achados = snapshot.registros.filter(function (r) {
      var texto = [r.titulo, r.resumo, r.agente || "", r.fonte_nome, (r.temas || []).join(" ")].join(" ").toLowerCase();
      return texto.indexOf(termo) !== -1;
    }).slice(0, 10);
    resultadoEl.appendChild(el("h3", achados.length + " registro(s) para \u201c" + termo + "\u201d"));
    if (!achados.length) {
      const vazio = el("p", "Nada encontrado no snapshot " + snapshot.versao + ". Tente outro termo (ex.: TikTok, biometria, dosimetria).", "resultado-vazio");
      vazio.dataset.estado = "vazio";
      resultadoEl.appendChild(vazio);
      return;
    }
    achados.forEach(function (r) { resultadoEl.appendChild(mostrarRegistro(r)); });
  }

  function listarSancoes() {
    var ano = document.getElementById("filtro-ano").value;
    var setor = document.getElementById("filtro-setor").value;
    var soMulta = document.getElementById("filtro-multa").checked;
    limparResultado();
    var lista = snapshot.registros.filter(function (r) {
      if (r.tipo !== "sancao") return false;
      if (ano && (r.data || "").indexOf(ano) !== 0) return false;
      if (setor && r.setor !== setor) return false;
      if (soMulta && !(r.valor_multa_brl > 0)) return false;
      return true;
    });
    resultadoEl.appendChild(el("h3", lista.length + " decisão(ões) sancionadora(s)"));
    if (!lista.length) {
      resultadoEl.appendChild(el("p", "Nenhuma decisão com esses filtros no snapshot."));
      return;
    }
    lista.forEach(function (r) { resultadoEl.appendChild(mostrarRegistro(r)); });
  }

  function estimarDosimetria() {
    var classe = document.getElementById("dos-class").value;
    var faturamento = Number(document.getElementById("dos-fat").value) || 0;
    var cessacao = document.getElementById("dos-cess").value;
    limparResultado();
    var percentual = { leve: 0.001, media: 0.005, grave: 0.01 }[classe];
    var base = faturamento * percentual;
    var desconto = { sem_cessacao: 0, antes_procedimento: 0.75, ate_instauracao: 0.5, ate_primeira_instancia: 0.3 }[cessacao];
    var estimado = Math.min(base * (1 - desconto), Math.min(faturamento * 0.02, 50000000));
    resultadoEl.appendChild(el("h3", "Estimativa de multa — infração " + classe));
    var p = el("p", "", "");
    p.appendChild(document.createTextNode("Valor estimado: "));
    p.appendChild(el("strong", "R$ " + estimado.toLocaleString("pt-BR", { minimumFractionDigits: 2 }), "valor"));
    resultadoEl.appendChild(p);
    resultadoEl.appendChild(el("p", "Valor-base: R$ " + base.toLocaleString("pt-BR", { minimumFractionDigits: 2 }) +
      " (faturamento × " + (percentual * 100).toFixed(1) + "% — percentual-base de referência desta ferramenta). " +
      "Desconto por cessação: " + Math.round(desconto * 100) + "%. " +
      "Teto legal: min(2% do faturamento, R$ 50 milhões por infração)."));
    mostrarAviso("ESTIMATIVA EDUCATIVA — não é parecer jurídico e não substitui a tabela oficial de valor-base do Anexo da Resolução CD/ANPD nº 4/2023. A dosimetria está em revisão pela Consulta Pública 03/2026.");
  }

  function calcularPrazo() {
    var data = document.getElementById("prazo-data").value;
    limparResultado();
    if (!data) {
      resultadoEl.appendChild(el("p", "Escolha a data da confirmação do incidente.", "resultado-vazio"));
      return;
    }
    var comunicacao = somarDiasUteis(data, 3);
    var relatorio = somarDiasUteis(comunicacao, 20);
    resultadoEl.appendChild(el("h3", "Prazo do art. 48 da LGPD"));
    resultadoEl.appendChild(el("p", "Confirmação do incidente: " + formatarData(data)));
    var p1 = el("p", "", "");
    p1.appendChild(document.createTextNode("Comunicar à ANPD e aos titulares até: "));
    p1.appendChild(el("strong", formatarData(comunicacao), "valor"));
    resultadoEl.appendChild(p1);
    var p2 = el("p", "", "");
    p2.appendChild(document.createTextNode("Relatório completo até: "));
    p2.appendChild(el("strong", formatarData(relatorio), "valor"));
    resultadoEl.appendChild(p2);
    mostrarAviso("Prazos em dias úteis (Res. CD/ANPD nº 15/2024), com feriados nacionais de 2026–2027. Feriados estaduais/municipais não entram no cálculo. A comunicação pode ser preliminar e complementada em 20 dias úteis.");
  }

  function trocarAba(nome) {
    ["busca", "sancoes", "dosimetria", "prazo"].forEach(function (aba) {
      document.getElementById("aba-" + aba).classList.toggle("ativa", aba === nome);
      document.getElementById("aba-" + aba).setAttribute("aria-selected", aba === nome ? "true" : "false");
      document.getElementById("painel-" + aba).classList.toggle("oculto", aba !== nome);
    });
  }

  function montarGrade() {
    var grade = document.getElementById("grade-ferramentas");
    FERRAMENTAS.forEach(function (f) {
      var cartao = document.createElement("div");
      cartao.className = "cartao-ferramenta";
      cartao.appendChild(el("h3", f.nome));
      cartao.appendChild(el("p", f.desc));
      cartao.appendChild(el("span", f.tag, "tag"));
      grade.appendChild(cartao);
    });
  }

  function carregar() {
    montarGrade();
    ["busca", "sancoes", "dosimetria", "prazo"].forEach(function (aba) {
      document.getElementById("aba-" + aba).addEventListener("click", function () { trocarAba(aba); });
    });
    document.getElementById("btn-busca").addEventListener("click", buscar);
    document.getElementById("busca").addEventListener("keydown", function (e) { if (e.key === "Enter") buscar(); });
    document.getElementById("btn-sancoes").addEventListener("click", listarSancoes);
    document.getElementById("btn-dosimetria").addEventListener("click", estimarDosimetria);
    document.getElementById("btn-prazo").addEventListener("click", calcularPrazo);

    buscarSnapshot();
  }

  function buscarSnapshot() {
    var carregando = resultadoEl.querySelector("[data-estado='carregando']");
    if (!carregando) {
      carregando = el("p", "Carregando o snapshot da ANPD…", "estado-carregando");
      carregando.setAttribute("data-estado", "carregando");
      carregando.setAttribute("role", "status");
      carregando.setAttribute("aria-busy", "true");
      resultadoEl.appendChild(carregando);
    }
    fetch("data/snapshot.json")
      .then(function (res) { if (!res.ok) throw new Error("snapshot indisponível"); return res.json(); })
      .then(function (dados) {
        var c = resultadoEl.querySelector("[data-estado='carregando']");
        if (c) c.remove();
        snapshot = dados;
        document.getElementById("num-registros").textContent = String(dados.registros.length);
        document.getElementById("num-versao").textContent = dados.versao;
        document.getElementById("meta-versao").textContent = dados.versao;
        document.getElementById("meta-data").textContent = dados.gerado_em;
        document.getElementById("meta-total").textContent = String(dados.registros.length) + " registros";
        document.getElementById("meta-diff").textContent = "primeira versão (24 adicionados)";
      })
      .catch(function () {
        document.getElementById("num-registros").textContent = "indisponível";
        var c = resultadoEl.querySelector("[data-estado='carregando']");
        if (c) c.remove();
        var erro = el("div", null, "estado-erro");
        erro.setAttribute("data-estado", "erro");
        erro.setAttribute("role", "alert");
        erro.appendChild(el("p", "Erro: não foi possível carregar o snapshot da ANPD. Confira a conexão e tente de novo — nenhum dado velho é exibido como se fosse atual."));
        var botao = el("button", "Tentar carregar de novo", "botao botao-verde");
        botao.type = "button";
        botao.addEventListener("click", function () { erro.remove(); buscarSnapshot(); });
        erro.appendChild(botao);
        resultadoEl.appendChild(erro);
      });
  }

  if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", carregar);
  } else {
    carregar();
  }
})();
