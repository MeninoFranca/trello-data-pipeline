import requests
import pandas as pd
import psycopg2
from psycopg2.extras import Json

URL_API = "http://127.0.0.1:8000/trello/cards"

DB_CONFIG = {
    "dbname": "",
    "user": "",
    "password": "",
    "host": "",
    "port": 9999
}


QUERY_UPSERT = """
INSERT INTO trello_cards (
    id_cartao, id_board, name, nome_lista, responsaveis,
    status_prazo, nivel_criticidade, data_criacao, data_entrega,
    ultima_att, link_trello, qtd_checklist, checklist_marcado, concluido
) VALUES (
    %(id_cartao)s, %(id_board)s, %(name)s, %(nome_lista)s, %(responsaveis)s,
    %(status_prazo)s, %(nivel_criticidade)s, %(data_criacao)s, %(data_entrega)s,
    %(ultima_att)s, %(link_trello)s, %(qtd_checklist)s, %(checklist_marcado)s, %(concluido)s
)
ON CONFLICT (id_cartao)
DO UPDATE SET
    id_board = EXCLUDED.id_board,
    name = EXCLUDED.name,
    nome_lista = EXCLUDED.nome_lista,
    responsaveis = EXCLUDED.responsaveis,
    status_prazo = EXCLUDED.status_prazo,
    nivel_criticidade = EXCLUDED.nivel_criticidade,
    data_criacao = EXCLUDED.data_criacao,
    data_entrega = EXCLUDED.data_entrega,
    ultima_att = EXCLUDED.ultima_att,
    link_trello = EXCLUDED.link_trello,
    qtd_checklist = EXCLUDED.qtd_checklist,
    checklist_marcado = EXCLUDED.checklist_marcado,
    concluido = EXCLUDED.concluido,
    updated_at = CURRENT_TIMESTAMP
RETURNING (xmax = 0) AS inserted;
"""

def limpar_data(data_str):
    #Remove o ' às ' para o banco entender a data corretamente
    if data_str and isinstance(data_str, str):
        return data_str.replace(" às ", " ")
    return data_str

try:
    response = requests.get(URL_API)
    if response.status_code != 200:
        raise Exception(f"Erro na API: {response.status_code}")
    dados_api = response.json()
    df = pd.DataFrame(dados_api)
    print(f"Recebidos {len(df)} registros da API.")

    # 2. CONECTAR NO BANCO
    conn = psycopg2.connect(**DB_CONFIG)
    cursor = conn.cursor()

    novos = 0
    atualizados = 0

    # 3. LOOP E UPSERT
    for index, row in df.iterrows():
        
        # Montamos o dicionário exato que a query espera (mapeando JSON -> SQL)
        dados_para_o_banco = {
            "id_cartao": row['idCard'],
            "id_board": row['idBoard'],
            "name": row['Nome'],
            "nome_lista": row['Lista'],
            # Converte lista ['Fulano', 'Ciclano'] para string "Fulano, Ciclano"
            "responsaveis": ", ".join(row['Membros']) if isinstance(row['Membros'], list) else str(row['Membros']),
            "status_prazo": row['situacao'],
            "nivel_criticidade": row['criticidade'],
            "data_criacao": limpar_data(row['data_criacao']),
            "data_entrega": limpar_data(row['data_entrega']),
            "ultima_att": limpar_data(row['ultima_att']),
            "link_trello": row['link_pra_ver'],
            "qtd_checklist": row['checklist_total'],
            "checklist_marcado": row['checklist_feito'],
            "concluido": row['Concluido']
        }

        # Executa a query passando o dicionário
        cursor.execute(QUERY_UPSERT, dados_para_o_banco)
        
        # Verifica o retorno para saber se criou ou atualizou (opcional, só pra estatística)
        foi_inserido = cursor.fetchone()[0]
        if foi_inserido:
            novos += 1
        else:
            atualizados += 1

    # 4. SALVAR E FECHAR
    conn.commit()
    cursor.close()
    conn.close()

    print(f" Novos registros criados: {novos}")
    print(f" Registros atualizados: {atualizados}")

except Exception as e:
    print(f" Ocorreu um erro: {e}")
    if 'conn' in locals() and conn:
        conn.rollback() # Desfaz alterações se der erro no meio
        conn.close()