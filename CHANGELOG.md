# Changelog

## 1.0.0 — 2026-12-15

- Lançamento do ARA 670 — Monitor de Menções (Python, só biblioteca
  padrão), família 6xx de Automação & Integrações.
- Menções locais importadas em JSON (redes, notícias, fóruns): sentimento
  positivo/neutro/negativo por léxico em português, com placar por menção
  e alcance somado por sentimento.
- Volume por fonte, série diária com detecção de picos (média + desvio e
  1,5× a média) e termos associados à marca.
- Alertas de pico, de menção negativa de grande alcance (≥ 1.000) e de
  clima negativo (≥ 40% de negativas), com ressalva honesta de que léxico
  é termômetro, não verdade.
- Nenhuma rede é consultada e nenhuma credencial é pedida: quem traz os
  dados é o usuário.
- UI-TV antiga em `127.0.0.1:6700`: antena de coelho, tela chuviscada com
  o sinal das menções, botão giratório que troca de canal (fonte), fita de
  alertas e mesa de importação.
- CLI `demo`, `analisar`, `grafico`, `serve`, `--version` e `help`;
  gráfico SVG gerado pelo próprio código, determinístico byte a byte.
