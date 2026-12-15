<p align="center"><img src="assets/demo.gif" alt="TV antiga sintonizando: tela chuviscada e barras das menções subindo dia a dia, com o pico em vermelho" width="720"></p>

<p align="center"><img src="assets/logo.svg" alt="Logo do ARA 670" width="120"></p>

# ARA 670 · Monitor de Menções

> **Sua marca vigiada em redes, notícias e fóruns.**

Parte da família **ARA 6xx — Automação & Integrações**. O Monitor recebe as
menções que **você importa** (exportadas de redes sociais, notícias e
fóruns) e sintoniza o sinal na TV antiga: **sentimento por léxico** em
português, **volume por fonte** (os "canais"), **série diária com detecção
de picos**, **termos associados** e **alertas** — pico de volume, menção
negativa de grande alcance e clima negativo.

**Privacidade primeiro:** nenhuma rede é consultada, nenhuma credencial é
pedida, nada sai da máquina. Quem traz os dados é você, em JSON.

> **Ressalva honesta:** sentimento por léxico é um termômetro grosseiro,
> não uma verdade. Ironia, sarcasmo e contexto escapam — use para enxergar
> tendência e pico, não para julgar uma menção isolada.

## O que ele faz

- **Sentimento positivo/neutro/negativo** por léxico pt-BR (com placar por
  menção) e **alcance somado por sentimento** — uma crítica vista por
  10 mil pessoas pesa mais que dez elogios de alcance 100.
- **Volume por fonte**: total, quebra de sentimento e alcance de cada canal.
- **Série diária e picos**: dia acima de média + desvio (e de 1,5× a média,
  mínimo 3 menções) vira pico destacado.
- **Termos associados**: palavras que mais acompanham a marca (fora
  stopwords e o próprio nome da marca) — é onde mora o "porquê" do pico.
- **Alertas**: pico de volume, negativas com alcance ≥ 1.000 e clima
  negativo (≥ 40% de negativas).
- Validação honesta: fonte/data/texto vazios, data fora de `AAAA-MM-DD` ou
  alcance negativo viram erro claro.

## Demo conferida (offline, determinística)

```console
$ ./bin/ara670 demo
Monitor de Menções — Café Serra Azul (2026-12-10 a 2026-12-14)
12 menções · 5 positivas · 2 neutras · 5 negativas
Alcance: positivo 4670 · negativo 18550

Volume por fonte (canais):
  rede social    7 menções (+4 =0 -3) · alcance 12350
  fórum          3 menções (+1 =1 -1) · alcance 1370
  notícia        2 menções (+0 =1 -1) · alcance 24800

Série diária (média 2.4/dia):
  2026-12-10  ██ 2
  2026-12-11  ██ 2
  2026-12-12  █████ 5  ← PICO
  2026-12-13  █ 1
  2026-12-14  ██ 2

Termos associados: atendimento (3) · fila (3) · demora (2) · hoje (2) · novo (2)

Alertas: 5
  ⚠ [pico] 2026-12-12 5 menções num dia (média 2.4)
  ⚠ [negativo de grande alcance] 2026-12-12 Clientes reclamam de demora...
  ⚠ [clima negativo]  5/12 menções negativas (42%)
```

<p align="center"><img src="assets/print.png" alt="TV antiga de tubo com antena de coelho, tela chuviscada mostrando a série diária com pico em vermelho e botões giratórios" width="760"></p>

<p align="center"><img src="assets/grafico.svg" alt="Gráfico gerado pelo próprio código: a TV com a série diária na tela" width="640"></p>

## Como rodar

Requer Python 3.12+ (só biblioteca padrão, zero dependências).

```console
./bin/ara670 demo                                  # marca fictícia, offline
./bin/ara670 analisar exemplo/mencoes-exemplo.json
./bin/ara670 grafico assets/grafico.svg            # SVG determinístico
./bin/ara670 serve                                 # TV em http://127.0.0.1:6700
./bin/ara670 --version
make check                                         # testes + diff do gráfico
```

### Formato de entrada

```json
{"marca": "Café Serra Azul",
 "mencoes": [
   {"fonte": "rede social", "autor": "@marina", "data": "2026-12-12",
    "texto": "O Café Serra Azul está maravilhoso!", "alcance": 1200}]}
```

Também aceita uma lista pura de menções. `alcance` é opcional (padrão 0).

## API local (só `127.0.0.1:6700`)

| Rota | O que devolve |
|---|---|
| `GET /api/health` | `{"ok":true,"agente":"ara670","porta":6700}` |
| `GET /api/demo` | relatório da demo em JSON |
| `POST /api/analisar` | relatório do JSON enviado |
| `GET /` | a TV antiga: antena de coelho, tela chuviscada com o sinal, botão giratório que troca de canal (fonte), fita de alertas e mesa de importação |

## Testes

```console
make test    # python3 -m unittest discover -s tests -v
make check   # + gráfico byte a byte, demo e exemplo
```

## Privacidade

Servidor apenas em `127.0.0.1`, sem rede externa, sem CDN, sem telemetria.
As menções nunca saem da máquina; nenhum login de rede social é pedido.

## Licença

MIT © 2026 allyxzs — veja [LICENSE](LICENSE).
