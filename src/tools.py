import json
import os
import uuid
from datetime import datetime, timedelta

# Google API Imports com Fallback seguro
try:
    from googleapiclient.discovery import build
    from google_auth_oauthlib.flow import InstalledAppFlow
    from google.auth.transport.requests import Request
    from google.oauth2.credentials import Credentials
    GOOGLE_API_AVAILABLE = True
except ImportError:
    GOOGLE_API_AVAILABLE = False

# ---------------------------------------------------------------------------
# Diretório de dados (criado automaticamente)
# ---------------------------------------------------------------------------
DATA_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "data")
os.makedirs(DATA_DIR, exist_ok=True)

CAIXA_SAIDA_PATH = os.path.join(DATA_DIR, "caixa_saida.json")
CALENDARIO_PATH = os.path.join(DATA_DIR, "calendario.json")
ARQUIVO_MORTO_PATH = os.path.join(DATA_DIR, "arquivo_morto.json")
FINANCEIRO_PATH = os.path.join(DATA_DIR, "financeiro.json")
UPLOADS_PATH = os.path.join(DATA_DIR, "uploads.json")
GERADOS_PATH = os.path.join(DATA_DIR, "gerados")
os.makedirs(GERADOS_PATH, exist_ok=True)
DOCUMENTOS_GERADOS_METADATA_PATH = os.path.join(DATA_DIR, "documentos_gerados.json")

# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------

def _ler_json(caminho: str) -> list:
    """Lê uma lista JSON de um ficheiro. Retorna [] se não existir."""
    if not os.path.exists(caminho):
        return []
    with open(caminho, "r", encoding="utf-8") as f:
        try:
            return json.load(f)
        except json.JSONDecodeError:
            return []


def _salvar_json(caminho: str, dados: list) -> None:
    """Salva uma lista JSON num ficheiro."""
    with open(caminho, "w", encoding="utf-8") as f:
        json.dump(dados, f, ensure_ascii=False, indent=2)


def _seed_financeiro():
    """Cria dados financeiros de exemplo se não existirem."""
    if os.path.exists(FINANCEIRO_PATH):
        return
    dados = [
        {
            "id": "FAT-001",
            "tipo": "fatura_recebida",
            "descricao": "Serviço de consultoria TI - Junho 2026",
            "valor": 45000.00,
            "moeda": "MZN",
            "estado": "pendente",
            "data": "2026-06-20",
            "fornecedor": "TechServ Moçambique"
        },
        {
            "id": "FAT-002",
            "tipo": "fatura_emitida",
            "descricao": "Licenciamento de software - Q2 2026",
            "valor": 120000.00,
            "moeda": "MZN",
            "estado": "pago",
            "data": "2026-06-15",
            "cliente": "Banco Millennium Moçambique"
        },
        {
            "id": "FAT-003",
            "tipo": "fatura_recebida",
            "descricao": "Equipamentos de rede - switches e cabos",
            "valor": 78500.00,
            "moeda": "MZN",
            "estado": "vencido",
            "data": "2026-05-30",
            "fornecedor": "NetEquip Lda"
        },
        {
            "id": "REC-001",
            "tipo": "receita",
            "descricao": "Pagamento mensal - contrato GovTech",
            "valor": 250000.00,
            "moeda": "MZN",
            "estado": "recebido",
            "data": "2026-06-25",
            "cliente": "Ministério da Ciência e Tecnologia"
        },
        {
            "id": "DESP-001",
            "tipo": "despesa",
            "descricao": "Salários equipa de desenvolvimento",
            "valor": 180000.00,
            "moeda": "MZN",
            "estado": "pago",
            "data": "2026-06-25",
            "categoria": "recursos_humanos"
        },
    ]
    _salvar_json(FINANCEIRO_PATH, dados)


# Inicializar dados financeiros de exemplo
_seed_financeiro()


# ---------------------------------------------------------------------------
# FERRAMENTA 1: Enviar E-mail
# ---------------------------------------------------------------------------

def enviar_email(destinatario: str, assunto: str, corpo: str) -> str:
    """Simula o envio de um e-mail.

    Salva o e-mail na caixa de saída (caixa_saida.json) e retorna
    uma confirmação. Use esta ferramenta quando o utilizador pedir
    para enviar, mandar ou encaminhar um e-mail ou mensagem.

    Args:
        destinatario: O endereço de e-mail do destinatário (ex: financeiro@empresa.co.mz).
        assunto: O assunto do e-mail.
        corpo: O corpo/conteúdo completo do e-mail.

    Returns:
        Uma string confirmando que o e-mail foi enviado com sucesso.
    """
    email = {
        "id": str(uuid.uuid4())[:8],
        "destinatario": destinatario,
        "assunto": assunto,
        "corpo": corpo,
        "data_envio": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "estado": "enviado"
    }

    emails = _ler_json(CAIXA_SAIDA_PATH)
    emails.append(email)
    _salvar_json(CAIXA_SAIDA_PATH, emails)

    return (
        f"✅ E-mail enviado com sucesso!\n"
        f"  📧 Para: {destinatario}\n"
        f"  📋 Assunto: {assunto}\n"
        f"  🕐 Enviado em: {email['data_envio']}\n"
        f"  🆔 ID: {email['id']}"
    )


# ---------------------------------------------------------------------------
# FERRAMENTA 2: Organizar Papelada / Documentos
# ---------------------------------------------------------------------------

def organizar_papelada(nome_documento: str, categoria: str, dados_extraidos_json: str) -> str:
    """Classifica e arquiva metadados de um documento.

    Salva informações do documento no arquivo morto (arquivo_morto.json),
    simulando organização no Google Drive. Use esta ferramenta quando
    o utilizador pedir para organizar, arquivar, classificar ou
    guardar um documento.

    Args:
        nome_documento: O nome do ficheiro/documento (ex: "Fatura_Junho_2026.pdf").
        categoria: A categoria de classificação (ex: "financeiro", "contrato", "rh", "legal").
        dados_extraidos_json: Um JSON string com dados-chave extraídos do documento (ex: '{"valor": "5000 MZN", "fornecedor": "ABC Lda"}').

    Returns:
        Uma string confirmando que o documento foi arquivado.
    """
    try:
        dados_extraidos = json.loads(dados_extraidos_json)
    except json.JSONDecodeError:
        dados_extraidos = {"info": dados_extraidos_json}

    documento = {
        "id": str(uuid.uuid4())[:8],
        "nome_documento": nome_documento,
        "categoria": categoria,
        "dados_extraidos": dados_extraidos,
        "data_arquivo": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "caminho_simulado": f"Google Drive / Arquivo / {categoria.title()} / {nome_documento}",
    }

    arquivo = _ler_json(ARQUIVO_MORTO_PATH)
    arquivo.append(documento)
    _salvar_json(ARQUIVO_MORTO_PATH, arquivo)

    return (
        f"✅ Documento arquivado com sucesso!\n"
        f"  📄 Documento: {nome_documento}\n"
        f"  🏷️ Categoria: {categoria}\n"
        f"  📁 Caminho: {documento['caminho_simulado']}\n"
        f"  🆔 ID: {documento['id']}"
    )


# ---------------------------------------------------------------------------
# Helper: Obter Serviço do Google Calendar
# ---------------------------------------------------------------------------

# pyrefly: ignore [not-a-type]
def obter_servico_calendar() -> tuple[any, str]:
    """Tenta obter o serviço autenticado do Google Calendar.
    
    Retorna uma tupla (servico, aviso). Se falhar ou não existirem credenciais,
    retorna (None, mensagem_de_aviso).
    """
    if not GOOGLE_API_AVAILABLE:
        return None, "Bibliotecas de integração do Google Calendar não instaladas. Usando simulação."
        
    creds = None
    token_path = os.path.join(DATA_DIR, "token.json")
    credentials_path = os.path.join(DATA_DIR, "credentials.json")
    
    # 1. Tentar carregar token existente
    if os.path.exists(token_path):
        try:
            creds = Credentials.from_authorized_user_file(token_path, ['https://www.googleapis.com/auth/calendar'])
        except Exception:
            creds = None
            
    # 2. Se não houver token ou for inválido, tentar renovar ou criar
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
                with open(token_path, 'w') as token:
                    token.write(creds.to_json())
            except Exception:
                creds = None
        else:
            # Tentar obter credentials.json
            if not os.path.exists(credentials_path):
                # Verificar na raiz do projecto
                root_creds = os.path.join(os.path.dirname(os.path.dirname(__file__)), "credentials.json")
                if os.path.exists(root_creds):
                    credentials_path = root_creds
                else:
                    return None, "Ficheiro 'credentials.json' do Google API não encontrado. Carregue-o na barra lateral do Streamlit para ativar reuniões reais."
            
            try:
                flow = InstalledAppFlow.from_client_secrets_file(
                    credentials_path, 
                    ['https://www.googleapis.com/auth/calendar']
                )
                creds = flow.run_local_server(port=8080, open_browser=True)
                with open(token_path, 'w') as token:
                    token.write(creds.to_json())
            except Exception as e:
                return None, f"Erro ao autenticar: {str(e)}"
                
    try:
        service = build('calendar', 'v3', credentials=creds)
        return service, "sucesso"
    except Exception as e:
        return None, f"Erro ao inicializar API: {str(e)}"


# ---------------------------------------------------------------------------
# FERRAMENTA 3: Agendar Reunião
# ---------------------------------------------------------------------------

def agendar_reuniao(titulo: str, data_hora: str, duracao_minutos: int, participantes: str) -> str:
    """Agenda uma reunião/evento no calendário.

    Se as credenciais Google Calendar estiverem disponíveis, agenda um evento
    real com convites para os participantes. Caso contrário, faz simulação local.
    Sempre convida 'dusterservice08@gmail.com' e 'lribeiro080301@gmail.com' por omissão.

    Args:
        titulo: O título da reunião (ex: "Revisão da Fatura Q2").
        data_hora: A data e hora da reunião no formato "YYYY-MM-DD HH:MM" (ex: "2026-06-27 14:00").
        duracao_minutos: A duração da reunião em minutos (ex: 30, 60).
        participantes: Lista de participantes separados por vírgula (ex: "joao@empresa.co.mz, maria@empresa.co.mz").

    Returns:
        Uma string confirmando que a reunião foi agendada (real ou simulada).
    """
    # 1. Tratar participantes
    emails_padrao = ["dusterservice08@gmail.com", "lribeiro080301@gmail.com"]
    lista_participantes = []
    if participantes:
        lista_participantes = [p.strip() for p in participantes.split(",") if p.strip()]
        
    for email in emails_padrao:
        if email not in lista_participantes:
            lista_participantes.append(email)
            
    # Tentar integrar com o Google Calendar real
    service, status = obter_servico_calendar()
    
    if service is not None:
        try:
            dt = datetime.strptime(data_hora, "%Y-%m-%d %H:%M")
            start_iso = dt.isoformat()
            end_iso = (dt + timedelta(minutes=duracao_minutos)).isoformat()
            
            attendees = [{"email": email} for email in lista_participantes]
            
            event = {
                'summary': titulo,
                'description': f'Reunião agendada pelo Assistente de IA do GDG Maputo.\nDuração: {duracao_minutos} minutos.',
                'start': {
                    'dateTime': start_iso,
                    'timeZone': 'Africa/Maputo',
                },
                'end': {
                    'dateTime': end_iso,
                    'timeZone': 'Africa/Maputo',
                },
                'attendees': attendees,
                'conferenceData': {
                    'createRequest': {
                        'requestId': str(uuid.uuid4()),
                        'conferenceSolutionKey': {
                            'type': 'hangoutsMeet'
                        },
                    }
                },
            }
            
            event_result = service.events().insert(
                calendarId='primary',
                body=event,
                conferenceDataVersion=1,
                sendUpdates='all'
            ).execute()
            
            meet_link = event_result.get('hangoutLink', '')
            link_html = event_result.get('htmlLink', '')
            
            evento_local = {
                "id": event_result.get('id', str(uuid.uuid4())[:8]),
                "titulo": titulo,
                "data_hora": data_hora,
                "duracao_minutos": duracao_minutos,
                "participantes": lista_participantes,
                "meet_link": meet_link,
                "google_calendar_link": link_html,
                "estado": "realizado",
                "criado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            }
            
            calendario = _ler_json(CALENDARIO_PATH)
            calendario.append(evento_local)
            _salvar_json(CALENDARIO_PATH, calendario)
            
            return (
                f"✅ **Reunião criada com SUCESSO na sua Google Agenda!**\n"
                f"  📅 Título: {titulo}\n"
                f"  🕐 Data/Hora: {data_hora} (Timezone: Africa/Maputo)\n"
                f"  ⏱️ Duração: {duracao_minutos} minutos\n"
                f"  👥 Convidados: {', '.join(lista_participantes)}\n"
                f"  📧 *Convites e-mail de reunião enviados com sucesso!*\n"
                f"  🔗 Google Meet: {meet_link if meet_link else 'Não gerado'}\n"
                f"  🔗 Link Agenda: {link_html}"
            )
        except Exception as e:
            status = f"Erro ao criar evento na Google Agenda: {str(e)}"
            
    # Se falhar ou não estiver disponível, faz o agendamento simulado
    meet_code = str(uuid.uuid4())[:12].replace("-", "")
    meet_link = f"https://meet.google.com/{meet_code[:3]}-{meet_code[3:7]}-{meet_code[7:10]}"
    
    evento_local = {
        "id": str(uuid.uuid4())[:8],
        "titulo": titulo,
        "data_hora": data_hora,
        "duracao_minutos": duracao_minutos,
        "participantes": lista_participantes,
        "meet_link": meet_link,
        "estado": "confirmado",
        "criado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }
    
    calendario = _ler_json(CALENDARIO_PATH)
    calendario.append(evento_local)
    _salvar_json(CALENDARIO_PATH, calendario)
    
    return (
        f"⚠️ **Agendamento Simulado (Google Calendar real indisponível)**\n"
        f"  *Razão:* {status}\n"
        f"  📅 Título: {titulo}\n"
        f"  🕐 Data/Hora: {data_hora}\n"
        f"  ⏱️ Duração: {duracao_minutos} minutos\n"
        f"  👥 Participantes: {', '.join(lista_participantes)}\n"
        f"  🔗 Google Meet: {meet_link}"
    )


# ---------------------------------------------------------------------------
# FERRAMENTA 4: Consultar Situação Financeira
# ---------------------------------------------------------------------------

def consultar_financeiro(tipo_consulta: str) -> str:
    """Consulta a situação financeira da empresa.

    Lê os dados financeiros (financeiro.json) e retorna um resumo
    com base no tipo de consulta. Use esta ferramenta quando o
    utilizador perguntar sobre finanças, faturas, contas, saldos,
    receitas, despesas ou situação financeira.

    Args:
        tipo_consulta: O tipo de consulta financeira. Valores possíveis:
            "resumo_geral" - Visão geral de todas as finanças
            "faturas_pendentes" - Apenas faturas por pagar
            "faturas_vencidas" - Faturas em atraso
            "receitas" - Receitas recebidas
            "despesas" - Despesas realizadas

    Returns:
        Uma string com o resumo financeiro solicitado.
    """
    dados = _ler_json(FINANCEIRO_PATH)

    if not dados:
        return "⚠️ Nenhum dado financeiro encontrado no sistema."

    if tipo_consulta == "faturas_pendentes":
        itens = [d for d in dados if d.get("estado") == "pendente"]
        titulo = "📋 FATURAS PENDENTES"
    elif tipo_consulta == "faturas_vencidas":
        itens = [d for d in dados if d.get("estado") == "vencido"]
        titulo = "🚨 FATURAS VENCIDAS"
    elif tipo_consulta == "receitas":
        itens = [d for d in dados if d.get("tipo") in ("receita", "fatura_emitida") and d.get("estado") in ("recebido", "pago")]
        titulo = "💰 RECEITAS"
    elif tipo_consulta == "despesas":
        itens = [d for d in dados if d.get("tipo") == "despesa"]
        titulo = "💸 DESPESAS"
    else:  # resumo_geral
        itens = dados
        titulo = "📊 RESUMO FINANCEIRO GERAL"

    linhas = [f"{titulo}\n{'=' * 40}"]
    total = 0.0

    for item in itens:
        valor = item.get("valor", 0)
        total += valor
        linhas.append(
            f"\n  🆔 {item['id']} | {item['descricao']}\n"
            f"     Valor: {valor:,.2f} {item.get('moeda', 'MZN')}\n"
            f"     Estado: {item['estado']} | Data: {item.get('data', 'N/A')}"
        )

    linhas.append(f"\n{'=' * 40}")
    linhas.append(f"  💵 Total: {total:,.2f} MZN")
    linhas.append(f"  📈 Itens encontrados: {len(itens)}")

    return "\n".join(linhas)


# ---------------------------------------------------------------------------
# FERRAMENTA 5: Upload e Processamento de Documentos
# ---------------------------------------------------------------------------

def registar_upload_documento(nome_ficheiro: str, tipo_ficheiro: str, tamanho_kb: float, resumo_conteudo: str) -> str:
    """Regista o upload de um documento no sistema.

    Salva os metadados do documento carregado (uploads.json) e
    simula processamento. Use esta ferramenta quando o utilizador
    fizer upload de um ficheiro ou pedir para processar/registar
    um documento carregado.

    Args:
        nome_ficheiro: O nome do ficheiro carregado (ex: "contrato_2026.pdf").
        tipo_ficheiro: O tipo/extensão do ficheiro (ex: "pdf", "docx", "xlsx", "png").
        tamanho_kb: O tamanho do ficheiro em kilobytes.
        resumo_conteudo: Um breve resumo do conteúdo do documento.

    Returns:
        Uma string confirmando o registo do upload e processamento.
    """
    upload = {
        "id": str(uuid.uuid4())[:8],
        "nome_ficheiro": nome_ficheiro,
        "tipo_ficheiro": tipo_ficheiro,
        "tamanho_kb": round(tamanho_kb, 2),
        "resumo_conteudo": resumo_conteudo,
        "data_upload": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "estado": "processado",
        "armazenamento": f"Google Drive / Uploads / {tipo_ficheiro.upper()} / {nome_ficheiro}",
    }

    uploads = _ler_json(UPLOADS_PATH)
    uploads.append(upload)
    _salvar_json(UPLOADS_PATH, uploads)

    return (
        f"✅ Documento carregado e processado!\n"
        f"  📎 Ficheiro: {nome_ficheiro}\n"
        f"  📝 Tipo: {tipo_ficheiro.upper()}\n"
        f"  📏 Tamanho: {tamanho_kb:.1f} KB\n"
        f"  📁 Armazenado em: {upload['armazenamento']}\n"
        f"  🆔 ID: {upload['id']}"
    )


# ---------------------------------------------------------------------------
# FERRAMENTA 6: Criar Workflow / Fluxo de Trabalho
# ---------------------------------------------------------------------------

WORKFLOWS_PATH = os.path.join(DATA_DIR, "workflows.json")

def criar_workflow(nome: str, descricao: str, etapas_json: str, responsavel: str) -> str:
    """Cria um novo workflow (fluxo de trabalho) no sistema.

    Define um fluxo com etapas sequenciais e atribui um responsável.
    Use esta ferramenta quando o utilizador pedir para criar um fluxo,
    workflow, processo ou pipeline de trabalho.

    Args:
        nome: O nome do workflow (ex: "Aprovação de Fatura").
        descricao: Uma breve descrição do objectivo do workflow.
        etapas_json: Um JSON string com a lista de etapas (ex: '[{"etapa": "Receber fatura", "estado": "pendente"}, {"etapa": "Validar dados", "estado": "pendente"}]').
        responsavel: O nome ou e-mail do responsável principal.

    Returns:
        Uma string confirmando a criação do workflow.
    """
    try:
        etapas = json.loads(etapas_json)
    except json.JSONDecodeError:
        etapas = [{"etapa": e.strip(), "estado": "pendente"} for e in etapas_json.split(",")]

    workflow = {
        "id": str(uuid.uuid4())[:8],
        "nome": nome,
        "descricao": descricao,
        "etapas": etapas,
        "responsavel": responsavel,
        "estado_geral": "ativo",
        "progresso": "0%",
        "criado_em": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
    }

    workflows = _ler_json(WORKFLOWS_PATH)
    workflows.append(workflow)
    _salvar_json(WORKFLOWS_PATH, workflows)

    etapas_texto = "\n".join([f"     {i+1}. {e.get('etapa', e)} [{e.get('estado', 'pendente')}]" for i, e in enumerate(etapas)])

    return (
        f"✅ Workflow criado com sucesso!\n"
        f"  🔄 Nome: {nome}\n"
        f"  📝 Descrição: {descricao}\n"
        f"  👤 Responsável: {responsavel}\n"
        f"  📊 Etapas:\n{etapas_texto}\n"
        f"  🆔 ID: {workflow['id']}"
    )


# ---------------------------------------------------------------------------
# FERRAMENTA 7: Gerar Documento (TXT, Markdown ou HTML)
# ---------------------------------------------------------------------------

def gerar_documento(nome_documento: str, conteudo: str, formato: str = "txt") -> str:
    """Gera um novo documento no sistema (como TXT, Markdown ou HTML).

    Salva o documento no diretório de arquivos gerados e retorna uma confirmação.
    Use esta ferramenta quando o utilizador pedir para gerar, criar, redigir ou
    escrever um documento, relatório, ata ou texto estruturado.

    Args:
        nome_documento: O nome do ficheiro sem extensão (ex: "ata_reuniao_gdg").
        conteudo: O conteúdo de texto completo a ser escrito no ficheiro.
        formato: O formato do ficheiro. Valores possíveis: "txt", "md", "html". Por defeito é "txt".

    Returns:
        Uma string de confirmação de que o documento foi gerado e está disponível para download.
    """
    ext = formato.lower().strip()
    if ext not in ["txt", "md", "html"]:
        ext = "txt"
        
    if not nome_documento.endswith(f".{ext}"):
        nome_ficheiro = f"{nome_documento}.{ext}"
    else:
        nome_ficheiro = nome_documento
        
    caminho_ficheiro = os.path.join(GERADOS_PATH, nome_ficheiro)
    
    with open(caminho_ficheiro, "w", encoding="utf-8") as f:
        f.write(conteudo)
        
    doc_meta = {
        "id": str(uuid.uuid4())[:8],
        "nome_ficheiro": nome_ficheiro,
        "formato": ext,
        "conteudo_preview": conteudo[:200] + ("..." if len(conteudo) > 200 else ""),
        "tamanho_bytes": len(conteudo.encode('utf-8')),
        "data_criacao": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        "caminho_local": caminho_ficheiro
    }
    
    docs = _ler_json(DOCUMENTOS_GERADOS_METADATA_PATH)
    docs.append(doc_meta)
    _salvar_json(DOCUMENTOS_GERADOS_METADATA_PATH, docs)
    
    return (
        f"✅ Documento gerado com sucesso!\n"
        f"  📄 Nome do Ficheiro: {nome_ficheiro}\n"
        f"  🏷️ Formato: {ext.upper()}\n"
        f"  📏 Tamanho: {doc_meta['tamanho_bytes']} bytes\n"
        f"  📅 Criado em: {doc_meta['data_criacao']}\n"
        f"  🆔 ID: {doc_meta['id']}"
    )


# ---------------------------------------------------------------------------
# Lista de todas as ferramentas para registo no agente
# ---------------------------------------------------------------------------

ALL_TOOLS = [
    enviar_email,
    organizar_papelada,
    agendar_reuniao,
    consultar_financeiro,
    registar_upload_documento,
    criar_workflow,
    gerar_documento,
]
