from fastapi import FastAPI, HTTPException
import requests
from datetime import datetime, timezone, timedelta
import os
from dotenv import load_dotenv

load_dotenv()

app = FastAPI(title="API Trello do França")

# Pegando as credenciais 
ID_DO_QUADRO_1 = os.getenv("TRELLO_BOARD_ID")
ID_DO_QUADRO_2 = os.getenv("TRELLO_BOARD_ID2")
CHAVE_MESTRA = os.getenv("TRELLO_KEY")
TOKEN_SECRETO = os.getenv("TRELLO_TOKEN")

# --- FUNÇÕES AUXILIARES (Aquele tapa no visual) ---

def descobrir_nascimento(id_hex):
    if not id_hex: return None
    try:
        timestamp = int(id_hex[0:8], 16)
        # Converte o timestamp para data UTC e depois ajusta para brasilia
        dt_utc = datetime.fromtimestamp(timestamp, tz=timezone.utc)
        dt_br = dt_utc.astimezone(timezone(timedelta(hours=-3)))
        return dt_br.isoformat()
    except:
        return None 

def deixar_bonito(data_feia_iso):
    #Formata data pra gente normal ler
    if not data_feia_iso: return None
    try:
        # Pega a data em UTC (o Trello manda com Z no final)
        dt_utc = datetime.fromisoformat(data_feia_iso.replace("Z", "+00:00"))
        
        # Converte para o horário de Brasília (UTC-3)
        dt_br = dt_utc.astimezone(timezone(timedelta(hours=-3)))
        
        return dt_br.strftime("%d/%m/%Y às %H:%M")
    except:
        return "Data Alienígena"

def checar_se_ta_ferrado(data_limite, ta_pronto):
    if not data_limite: return "Sem Prazo"
    if ta_pronto: return "Concluído" 
    
    agora = datetime.now(timezone.utc)
    deadline = datetime.fromisoformat(data_limite.replace('Z', '+00:00'))
    
    return "ATRASADO" if agora > deadline else "No Prazo"


def processar_quadro(board_id):
    if not board_id:
        return [] 

    base = "https://api.trello.com/1/boards"
    auth = f"key={CHAVE_MESTRA}&token={TOKEN_SECRETO}"
    
    urls = {
        "cards": f"{base}/{board_id}/cards?{auth}",
        "listas": f"{base}/{board_id}/lists?{auth}",
        "membros": f"{base}/{board_id}/members?{auth}"
    }

    try:
        # Puxando as dependências (Listas e Membros)
        req_listas = requests.get(urls["listas"])
        req_gente = requests.get(urls["membros"])
        
        if req_listas.status_code != 200 or req_gente.status_code != 200:
            print(f"Erro ao acessar dependências do quadro {board_id}")
            return []

        # Dicionários para busca rápida
        mapa_listas = {l['id']: l['name'] for l in req_listas.json()}
        mapa_galera = {m['id']: m['fullName'] for m in req_gente.json()}

        # Cards
        resp_cards = requests.get(urls["cards"])
        
        lista_formatada = []

        if resp_cards.status_code == 200:
            bagunca_bruta = resp_cards.json()
            
            for treco in bagunca_bruta:
                labels = treco.get('labels', [])
                nivel_bomba = labels[0].get('name') if labels else "De Boa"
                badges = treco.get('badges', {})
                
                os_culpados = [
                    mapa_galera.get(id_membro) 
                    for id_membro in treco.get('idMembers', []) 
                    if mapa_galera.get(id_membro)
                ]

                criado_em = descobrir_nascimento(treco.get('id'))
                prazo_final = treco.get('due')
                mexido_em = treco.get('dateLastActivity')
                
                situacao = checar_se_ta_ferrado(prazo_final, treco.get('dueComplete'))

                card_arrumadinho = {
                    "idBoard": board_id,
                    "idCard": treco.get('id'),
                    "Nome": treco.get('name'),
                    "Lista": mapa_listas.get(treco.get('idList'), "Limbo"),
                    "Membros": os_culpados,
                    "situacao": situacao,
                    "criticidade": nivel_bomba,
                    "data_criacao": deixar_bonito(criado_em),
                    "data_entrega": deixar_bonito(prazo_final),
                    "ultima_att": deixar_bonito(mexido_em),
                    "link_pra_ver": treco.get('shortUrl'),
                    "checklist_total": badges.get('checkItems', 0),
                    "checklist_feito": badges.get('checkItemsChecked', 0),
                    "Concluido": treco.get('dueComplete')
                }
                lista_formatada.append(card_arrumadinho)
            
            return lista_formatada
        else:
            print(f"Erro ao pegar cards do quadro {board_id}: {resp_cards.status_code}")
            return []
            
    except Exception as e:
        print(f"Deu ruim no quadro {board_id}: {str(e)}")
        return []

@app.get("/")
def home():
    return {"status": "APi on!", "docs": "Vai em /docs se tiver perdido"}

@app.get("/trello/cards")
def puxar_tudo_junto():

    # Verificação básica de segurança
    if not CHAVE_MESTRA or not TOKEN_SECRETO:
        raise HTTPException(status_code=500, detail="Faltou configurar a CHAVE ou o TOKEN no .env")

    # Verifica se pelo menos um quadro existe
    if not ID_DO_QUADRO_1 and not ID_DO_QUADRO_2:
        raise HTTPException(status_code=500, detail="Não tem nenhum ID de quadro no .env")

    lista_geral = []

    # Processa o primeiro quadro
    if ID_DO_QUADRO_1:
        cards_q1 = processar_quadro(ID_DO_QUADRO_1)
        lista_geral.extend(cards_q1)

    # Processa o segundo quadro
    if ID_DO_QUADRO_2:
        cards_q2 = processar_quadro(ID_DO_QUADRO_2)
        lista_geral.extend(cards_q2)

    return lista_geral