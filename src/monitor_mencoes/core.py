"""Núcleo do ARA 670 · Monitor de Menções.

Menções à marca importadas pelo usuário (redes, notícias, fóruns) em JSON
local: sentimento por léxico em português, volume por fonte, série por
dia com detecção de picos, termos associados e alertas. Nenhuma rede é
consultada, nenhuma credencial é pedida — quem traz os dados é o usuário.
Sentimento por léxico é um termômetro grosseiro, não uma verdade: ironia
e contexto escapam, e o relatório diz isso.
"""
import math
import re
import unicodedata
from collections import Counter
from datetime import date

VERSAO = "1.0.0"
PORTA = 6700

POSITIVAS = {
    "otimo", "excelente", "maravilhoso", "amei", "adoro", "recomendo",
    "parabens", "incrivel", "perfeito", "bom", "boa", "melhor", "feliz",
    "satisfeito", "rapido", "eficiente", "qualidade", "sucesso", "gostei",
    "lindo", "top", "show", "obrigado", "obrigada", "impecavel",
}
NEGATIVAS = {
    "pessimo", "horrivel", "ruim", "odio", "odeio", "vergonha", "absurdo",
    "descaso", "demora", "atraso", "problema", "erro", "falha", "quebrou",
    "sujo", "caro", "reclamacao", "nunca", "pior", "decepcionado",
    "frustrado", "golpe", "fraude", "enganacao", "lixo", "terrivel",
}
STOPWORDS = {
    "a", "o", "e", "de", "da", "do", "das", "dos", "em", "no", "na", "nos",
    "nas", "um", "uma", "que", "com", "para", "por", "se", "foi", "ser",
    "esta", "estao", "muito", "mais", "ja", "ao", "os", "as", "eu", "ele",
    "ela", "meu", "minha", "sobre", "tambem", "quando", "isso", "esse",
    "essa", "este", "esta", "sao", "tem", "como", "mas", "ou", "lhe",
}


class ErroMonitor(ValueError):
    pass


def sem_acento(texto):
    return "".join(
        c for c in unicodedata.normalize("NFD", texto.lower())
        if unicodedata.category(c) != "Mn"
    )


def palavras(texto):
    return re.findall(r"[a-z0-9]+", sem_acento(texto))


def sentimento(texto):
    """(rótulo, placar) por léxico; placar = positivas − negativas."""
    ws = palavras(texto)
    pos = sum(1 for w in ws if w in POSITIVAS)
    neg = sum(1 for w in ws if w in NEGATIVAS)
    placar = pos - neg
    rotulo = "positivo" if placar > 0 else "negativo" if placar < 0 else "neutro"
    return rotulo, placar


def _validar(mencoes):
    if not isinstance(mencoes, list) or not mencoes:
        raise ErroMonitor("nenhuma menção na entrada")
    for i, m in enumerate(mencoes, 1):
        if not isinstance(m, dict):
            raise ErroMonitor(f"menção {i}: esperado objeto JSON")
        for campo in ("fonte", "data", "texto"):
            if not m.get(campo):
                raise ErroMonitor(f"menção {i}: campo {campo} vazio")
        try:
            date.fromisoformat(str(m["data"])[:10])
        except ValueError:
            raise ErroMonitor(f"menção {i}: data inválida (use AAAA-MM-DD): {m['data']}")
        alcance = m.get("alcance", 0)
        if not isinstance(alcance, (int, float)) or alcance < 0:
            raise ErroMonitor(f"menção {i}: alcance deve ser número ≥ 0")


def analisar(entrada):
    """entrada: {"marca": str, "mencoes": [{fonte, autor, data, texto, alcance}]}"""
    if isinstance(entrada, list):
        entrada = {"mencoes": entrada}
    mencoes = entrada.get("mencoes")
    _validar(mencoes)
    marca = entrada.get("marca", "sua marca")
    termos_marca = set(palavras(marca))

    enriquecidas = []
    for m in mencoes:
        rotulo, placar = sentimento(m["texto"])
        enriquecidas.append({
            "fonte": m["fonte"],
            "autor": m.get("autor", "anônimo"),
            "data": str(m["data"])[:10],
            "texto": m["texto"],
            "alcance": int(m.get("alcance", 0)),
            "sentimento": rotulo,
            "placar": placar,
        })

    total = len(enriquecidas)
    por_sent = Counter(m["sentimento"] for m in enriquecidas)
    alcance_sent = Counter()
    for m in enriquecidas:
        alcance_sent[m["sentimento"]] += m["alcance"]

    fontes = {}
    for m in enriquecidas:
        f = fontes.setdefault(m["fonte"], {"fonte": m["fonte"], "total": 0,
                                            "positivo": 0, "neutro": 0,
                                            "negativo": 0, "alcance": 0})
        f["total"] += 1
        f[m["sentimento"]] += 1
        f["alcance"] += m["alcance"]
    por_fonte = sorted(fontes.values(), key=lambda f: (-f["total"], f["fonte"]))

    por_dia = Counter(m["data"] for m in enriquecidas)
    serie = [{"data": d, "total": por_dia[d]} for d in sorted(por_dia)]
    valores = [s["total"] for s in serie]
    media_dia = sum(valores) / len(valores)
    desvio = math.sqrt(sum((v - media_dia) ** 2 for v in valores) / len(valores))
    limiar = max(media_dia + desvio, media_dia * 1.5)
    picos = [s for s in serie if s["total"] > limiar and s["total"] >= 3]

    termos = Counter()
    for m in enriquecidas:
        for w in set(palavras(m["texto"])):
            if len(w) >= 4 and w not in STOPWORDS and w not in termos_marca:
                termos[w] += 1
    termos_associados = [
        {"termo": t, "mencoes": n}
        for t, n in sorted(termos.items(), key=lambda kv: (-kv[1], kv[0]))[:10]
        if n >= 2
    ]

    alertas = []
    for s in picos:
        alertas.append({"tipo": "pico", "data": s["data"],
                        "detalhe": f"{s['total']} menções num dia (média {media_dia:.1f})"})
    for m in sorted((m for m in enriquecidas if m["sentimento"] == "negativo"),
                    key=lambda m: -m["alcance"]):
        if m["alcance"] >= 1000:
            alertas.append({"tipo": "negativo de grande alcance",
                            "data": m["data"], "fonte": m["fonte"],
                            "autor": m["autor"], "alcance": m["alcance"],
                            "detalhe": m["texto"][:120]})
    neg = por_sent.get("negativo", 0)
    if total >= 5 and neg / total >= 0.4:
        alertas.append({"tipo": "clima negativo",
                        "detalhe": f"{neg}/{total} menções negativas ({100*neg/total:.0f}%)"})

    return {
        "marca": marca,
        "total": total,
        "periodo": {"de": serie[0]["data"], "ate": serie[-1]["data"]},
        "sentimento": {r: por_sent.get(r, 0) for r in ("positivo", "neutro", "negativo")},
        "alcance_por_sentimento": {r: alcance_sent.get(r, 0)
                                    for r in ("positivo", "neutro", "negativo")},
        "por_fonte": por_fonte,
        "serie_diaria": serie,
        "media_diaria": round(media_dia, 2),
        "picos": picos,
        "termos_associados": termos_associados,
        "alertas": alertas,
        "mencoes": sorted(enriquecidas,
                           key=lambda m: (m["data"], -m["alcance"])),
    }


def entrada_demo():
    return {
        "marca": "Café Serra Azul",
        "mencoes": [
            {"fonte": "rede social", "autor": "@marina", "data": "2026-12-10", "texto": "O Café Serra Azul novo está maravilhoso, recomendo demais!", "alcance": 1200},
            {"fonte": "rede social", "autor": "@roberto", "data": "2026-12-10", "texto": "Fila enorme no Café Serra Azul, demora absurda.", "alcance": 800},
            {"fonte": "notícia", "autor": "Jornal da Cidade", "data": "2026-12-11", "texto": "Café Serra Azul anuncia nova loja no centro e gera empregos.", "alcance": 15000},
            {"fonte": "fórum", "autor": "kenji88", "data": "2026-12-11", "texto": "Alguém sabe o horário do Café Serra Azul no domingo?", "alcance": 300},
            {"fonte": "rede social", "autor": "@paula", "data": "2026-12-12", "texto": "Atendimento péssimo hoje no Café Serra Azul, que vergonha.", "alcance": 5400},
            {"fonte": "rede social", "autor": "@diego", "data": "2026-12-12", "texto": "Café Serra Azul com preço caro e qualidade caiu, decepcionado.", "alcance": 2100},
            {"fonte": "fórum", "autor": "lucia_m", "data": "2026-12-12", "texto": "Também achei o atendimento ruim, problema na fila de novo.", "alcance": 450},
            {"fonte": "notícia", "autor": "Portal Vale", "data": "2026-12-12", "texto": "Clientes reclamam de demora no Café Serra Azul; empresa promete reforço.", "alcance": 9800},
            {"fonte": "rede social", "autor": "@ana", "data": "2026-12-12", "texto": "Apesar da fila, o café continua excelente. Amo o Serra Azul!", "alcance": 1600},
            {"fonte": "rede social", "autor": "@jorge", "data": "2026-12-13", "texto": "Serra Azul resolveu: atendimento rápido hoje, parabéns!", "alcance": 900},
            {"fonte": "fórum", "autor": "clara", "data": "2026-12-14", "texto": "O bolo do Café Serra Azul é perfeito, melhor da cidade.", "alcance": 620},
            {"fonte": "rede social", "autor": "@seujorge", "data": "2026-12-14", "texto": "Passando para dizer que o Serra Azul é top.", "alcance": 350},
        ],
    }


def demo():
    return analisar(entrada_demo())


def grafico_svg(relatorio=None):
    """SVG determinístico: TV antiga com a série diária na tela chuviscada."""
    r = relatorio or demo()
    serie = r["serie_diaria"]
    maior = max(s["total"] for s in serie) or 1
    largura_barra = 380 // max(len(serie), 1)
    partes = [
        '<svg xmlns="http://www.w3.org/2000/svg" width="720" height="440" viewBox="0 0 720 440">',
        '<rect width="720" height="440" fill="#2b2b33"/>',
        # antenas
        '<line x1="330" y1="92" x2="170" y2="18" stroke="#c0c0c8" stroke-width="5" stroke-linecap="round"/>',
        '<line x1="390" y1="92" x2="560" y2="14" stroke="#c0c0c8" stroke-width="5" stroke-linecap="round"/>',
        '<circle cx="170" cy="18" r="8" fill="#d64541"/><circle cx="560" cy="14" r="8" fill="#d64541"/>',
        # carcaça e tela
        '<rect x="90" y="92" width="540" height="300" rx="26" fill="#6b4a2f" stroke="#4a3220" stroke-width="6"/>',
        '<rect x="120" y="118" width="420" height="248" rx="42" fill="#16241b"/>',
    ]
    # chuvisco determinístico
    for i in range(90):
        x = 132 + (i * 53) % 396
        y = 130 + (i * 37) % 224
        partes.append(f'<rect x="{x}" y="{y}" width="3" height="3" fill="#9fb8a4" opacity="0.35"/>')
    partes.append(
        f'<text x="330" y="152" text-anchor="middle" font-family="Georgia,serif" '
        f'font-size="22" fill="#cfe8c8">Monitor de Menções</text>')
    partes.append(
        f'<text x="330" y="176" text-anchor="middle" font-family="Georgia,serif" '
        f'font-size="15" fill="#9fb8a4">{r["marca"]} · {r["total"]} menções · '
        f'{len(r["picos"])} pico(s)</text>')
    for i, s in enumerate(serie):
        h = int(120 * s["total"] / maior)
        x = 150 + i * largura_barra
        pico = any(p["data"] == s["data"] for p in r["picos"])
        cor = "#d64541" if pico else "#7fc97f"
        partes.append(f'<rect x="{x}" y="{330 - h}" width="{largura_barra - 8}" height="{h}" fill="{cor}"/>')
        partes.append(
            f'<text x="{x + (largura_barra - 8) // 2}" y="350" text-anchor="middle" '
            f'font-size="12" fill="#cfe8c8">{s["data"][8:10]}/{s["data"][5:7]}</text>')
    # botões giratórios
    for cy in (160, 232):
        partes.append(f'<circle cx="588" cy="{cy}" r="26" fill="#3d2a18" stroke="#c9a227" stroke-width="4"/>')
        partes.append(f'<line x1="588" y1="{cy}" x2="588" y2="{cy - 20}" stroke="#c9a227" stroke-width="4"/>')
    partes.append('<rect x="566" y="292" width="44" height="52" fill="#4a3220"/>')
    for i in range(5):
        partes.append(f'<line x1="572" y1="{302 + i * 9}" x2="604" y2="{302 + i * 9}" stroke="#2e1c0e" stroke-width="3"/>')
    partes.append(
        '<text x="360" y="424" text-anchor="middle" font-family="Georgia,serif" '
        'font-size="13" fill="#9a9aa8">ARA 670 · sentimento por léxico, tudo local</text>')
    partes.append("</svg>")
    return "\n".join(partes) + "\n"
