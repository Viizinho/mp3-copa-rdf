# Mini-Projeto 3 — Base de Conhecimento em RDF/RDFS/OWL: Copa do Mundo FIFA 2026

Base de conhecimento sobre a **Copa do Mundo FIFA 2026** — seleções, confederações, grupos,
estádios, cidades-sede, jogadores, técnicos e partidas — modelada em RDF/RDFS/OWL e
consultada com `rdflib` e SPARQL.

> **Nota:** dados de jogadores, técnicos, escalações e resultados de partidas são
> **ilustrativos/fictícios**, criados apenas para fins didáticos (o torneio real ainda está
> em andamento). Seleções, confederações, cidades-sede e estádios refletem informações
> públicas reais da edição de 2026 (primeira com 48 seleções, sediada por EUA, México e
> Canadá).

## Resumo da base

O arquivo [`base.ttl`](base.ttl) contém **407 triplas**, **19 classes**, **22 propriedades**
(12 de objeto, 10 de dados) e **52 indivíduos**, superando os mínimos exigidos
(8 classes / 10 propriedades / 25 indivíduos / 50 triplas).

## Principais entidades e classes

| Ramo | Classes |
| --- | --- |
| **Pessoa** | `Pessoa` → `Jogador` (→ `Goleiro`, `Defensor`, `MeioCampista`, `Atacante`), `Tecnico` |
| **Partida** | `Partida` → `PartidaFaseDeGrupos`, `PartidaMataMata` (→ `Oitavas`, `Quartas`, `Semifinal`, `Final`) |
| **Apoio** | `Selecao`, `Confederacao`, `Grupo`, `Estadio`, `CidadeSede` |

Indivíduos incluem 10 seleções (Brasil, Argentina, França, Alemanha, Espanha, Portugal,
Estados Unidos, México, Canadá, Japão), 5 confederações, 4 grupos, 4 cidades-sede, 4
estádios, 6 técnicos, 12 jogadores e 7 partidas (3 da fase de grupos e 4 do mata-mata,
incluindo a final).

### Construções OWL utilizadas (todas justificadas pelo domínio)

- **`owl:inverseOf`** entre `jogaPor` e `possuiJogador`.
- **`owl:SymmetricProperty`** em `enfrenta` — se A enfrenta B em uma partida, B necessariamente enfrenta A.
- **`owl:TransitiveProperty`** em `avancaPara` — representa a progressão no chaveamento mata-mata.
- **`owl:FunctionalProperty` + `owl:InverseFunctionalProperty`** em `siglaFIFA` — cada seleção tem uma única sigla, e cada sigla identifica uma única seleção.
- **`owl:disjointWith`** entre `Goleiro`/`Atacante` e entre `PartidaFaseDeGrupos`/`PartidaMataMata` — categorias mutuamente exclusivas.

## Explicação básica da taxonomia

A hierarquia de classes tem pelo menos dois níveis abaixo da raiz nos dois ramos centrais:
`Pessoa → Jogador → Goleiro/Defensor/MeioCampista/Atacante` (posição em campo) e
`Partida → PartidaMataMata → Oitavas/Quartas/Semifinal/Final` (fase do chaveamento). Isso
permite consultas que generalizam por categoria (ex.: "toda partida mata-mata") sem perder
a granularidade de identificar a fase exata ou a posição específica do jogador.

## Consultas implementadas (`app.py`)

**Parte 1 — `g.triples()` (6 consultas):** sujeito fixo, predicado fixo, objeto fixo,
sujeito+predicado fixos, predicado+objeto fixos, e uma combinação ampla por tipo de classe.

**Parte 2 — SPARQL (9 consultas):**

1. `SELECT` — nome e sigla FIFA de todas as seleções.
2. `SELECT` com `FILTER` — jogadores com 3 ou mais gols na copa.
3. `SELECT` com `COUNT`/`GROUP BY`/`ORDER BY` — jogadores cadastrados por seleção.
4. `SELECT` com junções múltiplas — partidas do mata-mata com mandante, placar, visitante e estádio.
5. `ASK` — alguma seleção da CONCACAF chegou a enfrentar uma da CONMEBOL?
6. `CONSTRUCT` — subgrafo simplificado seleção→confederação.
7. `INSERT DATA` — cadastro de uma seleção classificada via repescagem.
8. `DELETE DATA` — remoção de um confronto duplicado.
9. `DELETE/INSERT ... WHERE` — correção do grupo de uma seleção.

> Observações técnicas: (1) como `rdflib` não faz inferência RDFS por padrão, as consultas
> que filtram por classes-pai (`:Jogador`, `:PartidaMataMata`) usam o caminho de propriedade
> `?tipo rdfs:subClassOf* :Classe` para também alcançar indivíduos tipados apenas como
> subclasse. (2) pela mesma razão, a consulta `ASK` sobre `enfrenta` testa as duas direções
> (`UNION`), já que a simetria é uma axioma declarado (`owl:SymmetricProperty`) e não é
> materializada automaticamente sem um reasoner.

## Instruções de execução

Pré-requisitos: Python 3.9+ e `rdflib`.

```bash
pip install rdflib
python3 app.py
```

O script carrega `base.ttl`, executa todas as consultas da Parte 1 e da Parte 2 (incluindo
os três updates) e imprime cada resultado numerado com seu propósito no terminal.

## Estrutura do repositório

```
.
├── base.ttl      # base de conhecimento em Turtle
├── app.py        # aplicação de consultas (rdflib + SPARQL)
└── README.md
```

## Equipe

_Preencher com os nomes dos integrantes (até 4 alunos, preferencialmente a mesma equipe dos MP1/MP2)._
