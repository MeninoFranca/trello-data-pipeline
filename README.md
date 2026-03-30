# 🚀 Pipeline de Dados: Trello API → PostgreSQL

Projeto prático de engenharia de dados para extrair, transformar e carregar (ETL) informações de gestão de tarefas do Trello para um banco relacional PostgreSQL.

O objetivo do pipeline é eliminar atualizações manuais de planilhas e garantir que dashboards e relatórios utilizem dados confiáveis, atualizados e centralizados.

<img width="1280" height="714" alt="image" src="https://github.com/user-attachments/assets/df46d18d-80c0-4dab-9655-e2fc82340bea" />

---

## 🛠️ Tecnologias e Ferramentas

- Python 3  
- FastAPI — API intermediária para padronização e limpeza do JSON do Trello  
- Pandas — manipulação e estruturação dos dados  
- Psycopg2 — conexão e execução de comandos SQL  
- PostgreSQL — armazenamento relacional com lógica de upsert  

---

## 🧩 Arquitetura do Pipeline

Fluxo geral do processo:

Trello API → FastAPI → Pandas → PostgreSQL → BI/Dashboards

Responsabilidades:

- Extração: coleta dos cartões via API do Trello  
- Transformação: limpeza, padronização e enriquecimento dos dados  
- Carga: inserção e atualização incremental no PostgreSQL  

---

## 📂 Estrutura do Projeto

O projeto está dividido em dois módulos principais:

### Api_Trello.py — Extração e Transformação

Responsável por:

- Conectar na API oficial do Trello utilizando variáveis de ambiente  
- Buscar cartões dos boards configurados  
- Converter timestamps para datas legíveis  
- Relacionar IDs com nomes de responsáveis  
- Entregar um payload limpo e estruturado  

---

### Input_Trello.py — Carga no Banco (Opcional)

Responsável por:

- Consumir a API local criada no passo anterior  
- Converter os dados para DataFrame  
- Executar upsert no PostgreSQL utilizando ON CONFLICT  
- Atualizar registros já existentes quando necessário  

---

## ⚙️ Como Executar

### 1. Clone o repositório

```bash
git clone https://github.com/MeninoFranca/trello-data-pipeline.git
cd trello-data-pipeline
```

---

### 2. Instale as dependências

Recomenda-se o uso de ambiente virtual (venv).

```bash
pip install fastapi uvicorn requests pandas psycopg2-binary python-dotenv
```

---

### 3. Configure as variáveis de ambiente

Crie um arquivo `.env` na raiz do projeto baseado no `.env.example`.

Exemplo:

```env
# Trello
TRELLO_BOARD_ID=seu_id_do_quadro
TRELLO_BOARD_ID2=seu_id_do_quadro_2
TRELLO_KEY=sua_key
TRELLO_TOKEN=seu_token

# PostgreSQL (opcional)
DB_HOST=
DB_PORT=
DB_NAME=seu_banco
DB_USER=seu_usuario
DB_PASSWORD=sua_senha
```

---

### 4. Inicie a API local

```bash
uvicorn Api_Trello:app --reload
```

Após subir o servidor, acesse no navegador:

http://127.0.0.1:8000/docs

A interface Swagger permite testar os endpoints de forma interativa.

---

## 🗄️ Integração com PostgreSQL (Opcional)

Caso deseje persistir o histórico das tarefas no banco, siga os passos abaixo.

### 5. Criar a tabela no PostgreSQL

Execute o DDL abaixo:

```sql
CREATE TABLE trello_cards (
    id_cartao VARCHAR(50) PRIMARY KEY,
    id_board VARCHAR(50),
    name VARCHAR(255),
    nome_lista VARCHAR(100),
    responsaveis TEXT,
    status_prazo VARCHAR(50),
    nivel_criticidade VARCHAR(50),
    data_criacao TIMESTAMP,
    data_entrega TIMESTAMP,
    ultima_att TIMESTAMP,
    link_trello VARCHAR(255),
    qtd_checklist INTEGER,
    checklist_marcado INTEGER,
    concluido BOOLEAN,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

---

### 6. Executar a carga

Com a API rodando em um terminal, execute em outro:

```bash
python Input_Trello.py
```

O console exibirá a quantidade de registros inseridos e atualizados.

---

## 📈 Possíveis Evoluções

- Orquestração com Airflow  
- Containerização com Docker  
- Monitoramento do pipeline  
- Testes automatizados  
- Integração direta com ferramentas de BI  

---

## 👨‍💻 Autor

Filipe França  
Data Analyst Jr| Engenharia de Dados em formação  
Brasil  

---

## 📄 Licença

Projeto desenvolvido para fins educacionais e de portfólio.
