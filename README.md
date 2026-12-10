# bcb.md

As normas do Banco Central do Brasil e do Conselho Monetário Nacional em Markdown, organizadas para serem lidas
por IAs. Projeto irmão do [dou.md](https://github.com/andre991/dou.md), com o mesmo formato.


## Fonte

A [Busca de Normas do BCB](https://www.bcb.gov.br/estabilidadefinanceira/buscanormas), pelas rotas JSON que a
própria página usa (sem login): uma busca por período e uma consulta por norma, que devolve o texto em HTML.
Essas rotas não têm documentação oficial e podem mudar; a sonda da CI guarda as respostas brutas para conferência.

## Onde estão os dados

Pasta [`dados/`](dados/), em `<tipo>/<ano>/<tipo>-<número>.md`, por exemplo
`dados/resolucao-cmn/2026/resolucao-cmn-05200.md`. Tipos: `resolucao-cmn`, `resolucao-bcb`, `resolucao-conjunta`,
`circular`, `carta-circular`, `instrucao-normativa-bcb`, `comunicado` e outros que aparecerem na fonte.

## Formato de cada norma

```markdown
---
id: "resolucao-cmn-5200"
tipo: "Resolução CMN"
numero: "5200"
titulo: "Resolução CMN nº 5.200"
data_publicacao: "2026-11-27"
orgao: "Departamento de Regulação do Sistema Financeiro"
ementa: "Dispõe sobre ..."
revogada: false
cancelada: false
url: "https://www.bcb.gov.br/estabilidadefinanceira/exibenormativo?tipo=..."
fonte: "Banco Central do Brasil - Busca de Normas"
---
# Resolução CMN nº 5.200

> **Ementa:** Dispõe sobre ...

Texto da norma, com negrito, listas e tabelas em Markdown.
```

## Como funciona

| Workflow | Quando | O que faz |
|---|---|---|
| **Bot diário do BCB** | todo dia, 9h de Brasília | Baixa as normas dos últimos 10 dias (pega as novas e as que mudaram, como revogações recentes) e grava em `dados/` |
| **Carga do histórico do BCB** | a cada 2 horas, até completar | Processa até quatro anos por execução, com um commit por ano, do ano atual para trás, e registra cada ano em [`estado/historico.csv`](estado/historico.csv). Para sozinho depois de 3 anos seguidos sem normas |

Os dois gravam no mesmo branch e nunca rodam ao mesmo tempo.

## Rodando localmente

```bash
python -m bcb_md sondar --de 2026-11-01 --ate 2026-11-30            # guarda respostas brutas em sonda/
python -m bcb_md coletar --de 2026-11-01 --ate 2026-11-30 --saida dados
python -m bcb_md coletar --dias 10                                   # o que o bot diário faz
python -m bcb_md historico --anos 1                                  # próximo ano do histórico
python -m pytest -q
```
