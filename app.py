"""
Mini-Projeto 3 - Aplicacao de consultas (dominio: Copa do Mundo 2026)
Carrega base.ttl com rdflib e executa:
  Parte 1: 6 consultas com g.triples()
  Parte 2: 9 consultas SPARQL (SELECT c/ FILTER, SELECT c/ ORDER BY/agregacao,
           ASK, CONSTRUCT, INSERT, DELETE, DELETE/INSERT)

Uso:
    python3 app.py
"""

import rdflib
from rdflib import Namespace, RDF, RDFS, OWL

TTL_FILE = "base.ttl"
NS = Namespace("http://www.example.org/copa2026#")


def linha(titulo):
    print("\n" + "=" * 78)
    print(titulo)
    print("=" * 78)


def curto(termo):
    """Reduz uma URI ao seu sufixo (nome local) para leitura mais facil."""
    s = str(termo)
    if "#" in s:
        return s.split("#")[-1]
    return s


# ---------------------------------------------------------------------------
# PARTE 1 - Consultas com g.triples()
# ---------------------------------------------------------------------------

def parte1_triples(g):
    linha("PARTE 1 - CONSULTAS COM g.triples()")

    # Consulta 1: sujeito fixo, predicado e objeto variaveis
    # Proposito: listar todos os dados cadastrados da selecao Brasil
    print("\n[1] Sujeito fixo (:Brasil, ?, ?) - todos os dados da selecao Brasil")
    for s, p, o in g.triples((NS.Brasil, None, None)):
        print(f"    {curto(p)} -> {curto(o)}")

    # Consulta 2: predicado fixo, sujeito e objeto variaveis
    # Proposito: listar todas as relacoes de confronto (enfrenta) da base
    print("\n[2] Predicado fixo (?, :enfrenta, ?) - todos os confrontos cadastrados")
    for s, p, o in g.triples((None, NS.enfrenta, None)):
        print(f"    {curto(s)} enfrenta {curto(o)}")

    # Consulta 3: objeto fixo, sujeito e predicado variaveis
    # Proposito: descobrir tudo relacionado ao estadio Azteca
    print("\n[3] Objeto fixo (?, ?, :EstadioAzteca) - o que aponta para o Estadio Azteca")
    for s, p, o in g.triples((None, None, NS.EstadioAzteca)):
        print(f"    {curto(s)} {curto(p)} EstadioAzteca")

    # Consulta 4: sujeito e predicado fixos, objeto variavel
    # Proposito: quem venceu a final da Copa
    print("\n[4] Sujeito+predicado fixos (:FinalCopa2026, :venceu, ?) - campeao da copa")
    for s, p, o in g.triples((NS.FinalCopa2026, NS.venceu, None)):
        print(f"    Vencedor da final: {curto(o)}")

    # Consulta 5: predicado e objeto fixos, sujeito variavel
    # Proposito: quais partidas o Brasil venceu
    print("\n[5] Predicado+objeto fixos (?, :venceu, :Brasil) - partidas vencidas pelo Brasil")
    for s, p, o in g.triples((None, NS.venceu, NS.Brasil)):
        print(f"    {curto(s)} venceu -> Brasil")

    # Consulta 6 (extra): combinacao ampla por tipo de classe
    # Proposito: listar todos os individuos da classe Atacante
    print("\n[6] Combinacao ampla (?, rdf:type, :Atacante) - todos os atacantes cadastrados")
    for s, p, o in g.triples((None, RDF.type, NS.Atacante)):
        print(f"    {curto(s)}")


# ---------------------------------------------------------------------------
# PARTE 2 - Consultas SPARQL
# ---------------------------------------------------------------------------

PREFIXO = """
PREFIX : <http://www.example.org/copa2026#>
PREFIX rdf: <http://www.w3.org/1999/02/22-rdf-syntax-ns#>
PREFIX rdfs: <http://www.w3.org/2000/01/rdf-schema#>
PREFIX owl: <http://www.w3.org/2002/07/owl#>
PREFIX xsd: <http://www.w3.org/2001/XMLSchema#>
"""


def parte2_sparql(g):
    linha("PARTE 2 - CONSULTAS SPARQL")

    # --- SPARQL 1: SELECT simples ---
    # Proposito: nome e sigla FIFA de todas as selecoes
    print("\n[1] SELECT - nome e sigla FIFA de todas as selecoes")
    q1 = PREFIXO + """
    SELECT ?nomeSelecao ?sigla WHERE {
        ?s a :Selecao ; :nome ?nomeSelecao ; :siglaFIFA ?sigla .
    } ORDER BY ?nomeSelecao
    """
    for row in g.query(q1):
        print(f"    {row.nomeSelecao} ({row.sigla})")

    # --- SPARQL 2: SELECT com FILTER ---
    # Proposito: jogadores com 3 ou mais gols marcados na copa
    print("\n[2] SELECT com FILTER - jogadores com 3+ gols na copa")
    q2 = PREFIXO + """
    SELECT ?nomeJogador ?gols WHERE {
        ?j a ?tipo ; :nome ?nomeJogador ; :golsNaCopa ?gols .
        ?tipo rdfs:subClassOf* :Jogador .
        FILTER (?gols >= 3)
    } ORDER BY DESC(?gols)
    """
    for row in g.query(q2):
        print(f"    {row.nomeJogador}: {row.gols} gol(s)")

    # --- SPARQL 3: SELECT com ORDER BY + agregacao (COUNT/GROUP BY) ---
    # Proposito: quantos jogadores cada selecao tem cadastrados na base
    print("\n[3] SELECT com agregacao (COUNT) + ORDER BY - jogadores cadastrados por selecao")
    q3 = PREFIXO + """
    SELECT ?nomeSelecao (COUNT(?jogador) AS ?qtdJogadores) WHERE {
        ?jogador a ?tipo ; :jogaPor ?selecao .
        ?tipo rdfs:subClassOf* :Jogador .
        ?selecao :nome ?nomeSelecao .
    }
    GROUP BY ?nomeSelecao
    ORDER BY DESC(?qtdJogadores)
    """
    for row in g.query(q3):
        print(f"    {row.nomeSelecao}: {row.qtdJogadores} jogador(es)")

    # --- SPARQL 4: SELECT com juncoes multiplas ---
    # Proposito: para cada partida mata-mata, mandante, visitante, placar e estadio
    print("\n[4] SELECT com juncoes multiplas - partidas mata-mata com placar e estadio")
    q4 = PREFIXO + """
    SELECT ?nomePartida ?nomeMandante ?placarM ?placarV ?nomeVisitante ?nomeEstadio WHERE {
        ?p a ?tipo ; :nome ?nomePartida ;
           :mandante ?mand ; :visitante ?vis ;
           :placarMandante ?placarM ; :placarVisitante ?placarV ;
           :realizadaEm ?est .
        ?tipo rdfs:subClassOf* :PartidaMataMata .
        ?mand :nome ?nomeMandante .
        ?vis :nome ?nomeVisitante .
        ?est :nome ?nomeEstadio .
    } ORDER BY ?nomePartida
    """
    for row in g.query(q4):
        print(f"    {row.nomePartida}: {row.nomeMandante} {row.placarM} x {row.placarV} {row.nomeVisitante} ({row.nomeEstadio})")

    # --- SPARQL 5: ASK ---
    # Proposito: existe alguma selecao da CONCACAF que chegou a enfrentar uma seleção da CONMEBOL?
    print("\n[5] ASK - alguma selecao da CONCACAF enfrentou alguma da CONMEBOL?")
    q5 = PREFIXO + """
    ASK {
        ?a :pertenceAConfederacao :CONCACAF .
        ?b :pertenceAConfederacao :CONMEBOL .
        { ?a :enfrenta ?b } UNION { ?b :enfrenta ?a }
    }
    """
    resultado5 = g.query(q5)
    print(f"    Resultado: {resultado5.askAnswer}")

    # --- SPARQL 6: CONSTRUCT ---
    # Proposito: construir um subgrafo simplificado "selecao -> confederacao"
    print("\n[6] CONSTRUCT - subgrafo simplificado selecao->confederacao")
    q6 = PREFIXO + """
    CONSTRUCT {
        ?selecao :pertenceResumidoA ?confed .
    } WHERE {
        ?selecao a :Selecao ; :pertenceAConfederacao ?confed .
    }
    """
    grafo_construido = g.query(q6).graph
    print(f"    Triplas geradas no novo grafo: {len(grafo_construido)}")
    for s, p, o in list(grafo_construido)[:5]:
        print(f"      {curto(s)} pertenceResumidoA {curto(o)}")
    print("      ... (mostrando apenas as 5 primeiras)")

    # --- SPARQL 7: UPDATE - INSERT DATA ---
    # Proposito: registrar uma nova selecao classificada de ultima hora (repescagem)
    print("\n[7] UPDATE (INSERT DATA) - adicionando selecao 'Colombia' via repescagem")
    antes = len(g)
    u7 = PREFIXO + """
    INSERT DATA {
        :Colombia a :Selecao ;
            :nome "Colômbia" ;
            :siglaFIFA "COL" ;
            :pertenceAConfederacao :CONMEBOL ;
            :membroDoGrupo :GrupoC .
    }
    """
    g.update(u7)
    print(f"    Triplas antes: {antes} | depois: {len(g)}")
    verifica = list(g.triples((NS.Colombia, NS.nome, None)))
    print(f"    Verificacao -> :Colombia :nome {verifica[0][2] if verifica else 'NAO ENCONTRADO'}")

    # --- SPARQL 8: UPDATE - DELETE DATA ---
    # Proposito: remover um confronto cadastrado incorretamente (empate registrado 2x)
    print("\n[8] UPDATE (DELETE DATA) - removendo confronto duplicado Argentina/Espanha")
    antes = len(g)
    existe_antes = (NS.Argentina, NS.enfrenta, NS.Espanha) in g
    u8 = PREFIXO + """
    DELETE DATA {
        :Argentina :enfrenta :Espanha .
    }
    """
    g.update(u8)
    existe_depois = (NS.Argentina, NS.enfrenta, NS.Espanha) in g
    print(f"    Existia antes: {existe_antes} | Existe depois: {existe_depois}")
    print(f"    Triplas antes: {antes} | depois: {len(g)}")

    # --- SPARQL 9: UPDATE - DELETE/INSERT (WHERE) ---
    # Proposito: corrigir o grupo do Japao, que na verdade caiu no Grupo D
    print("\n[9] UPDATE (DELETE/INSERT ... WHERE) - corrigindo grupo do Japao")
    antes_grupo = list(g.objects(NS.Japao, NS.membroDoGrupo))
    u9 = PREFIXO + """
    DELETE { :Japao :membroDoGrupo ?grupoAntigo . }
    INSERT { :Japao :membroDoGrupo :GrupoD . }
    WHERE  { :Japao :membroDoGrupo ?grupoAntigo . }
    """
    g.update(u9)
    depois_grupo = list(g.objects(NS.Japao, NS.membroDoGrupo))
    print(f"    Grupo antes: {[curto(x) for x in antes_grupo]}")
    print(f"    Grupo depois: {[curto(x) for x in depois_grupo]}")

    return g


def main():
    g = rdflib.Graph()
    g.parse(TTL_FILE, format="turtle")
    print(f"Base carregada: {TTL_FILE} ({len(g)} triplas)")

    parte1_triples(g)
    g = parte2_sparql(g)

    linha("FIM DA EXECUCAO")
    print(f"Total de triplas ao final (apos updates): {len(g)}")


if __name__ == "__main__":
    main()
