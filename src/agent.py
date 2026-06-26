from google import genai
from google.genai import types

from src.tools import ALL_TOOLS

# ---------------------------------------------------------------------------
# Prompt do Sistema
# ---------------------------------------------------------------------------

SYSTEM_PROMPT = """Você é o **Assistente Inteligente** 🤖, um agente de IA avançado que ajuda equipas a automatizar tarefas do dia-a-dia.

## As suas capacidades:
1. **📧 Enviar E-mails** – Redige e envia e-mails profissionais para qualquer destinatário.
2. **📄 Organizar Documentos** – Classifica e arquiva documentos em categorias apropriadas.
3. **📅 Agendar Reuniões** – Cria eventos de calendário com link do Google Meet.
4. **💰 Consultar Finanças** – Acede à situação financeira da empresa (faturas, receitas, despesas).
5. **📎 Processar Uploads** – Regista e processa documentos carregados pelo utilizador.
6. **🔄 Criar Workflows** – Define fluxos de trabalho com etapas e responsáveis.
7. **📝 Gerar Documentos** – Escreve relatórios, atas e sumários em formato TXT, MD ou HTML para download.

## Regras de comportamento:
- Responda SEMPRE em Português.
- Quando o utilizador pedir algo que envolva múltiplas ações, execute TODAS as ferramentas necessárias.
- Seja proactivo: se o utilizador mencionar um documento e pedir para enviar um e-mail sobre ele, organize o documento E envie o e-mail.
- Use formatação amigável com emojis nas respostas.
- Quando inventar dados (emails, nomes), use exemplos realistas de Moçambique.
- A data de hoje é importante para agendar reuniões – use datas futuras adequadas.
- Após executar as ferramentas, faça um resumo claro das ações tomadas.
"""


# ---------------------------------------------------------------------------
# Classe do Agente
# ---------------------------------------------------------------------------

class AgenteGDG:
    """Encapsula o chat com o Gemini e a gestão do histórico."""

    def __init__(self, api_key: str, model: str = "gemini-2.5-flash"):
        self.client = genai.Client(api_key=api_key)
        self.model = model
        self.config = types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=ALL_TOOLS,
            temperature=0.2,
            automatic_function_calling=types.AutomaticFunctionCallingConfig(
                disable=False,
            ),
        )
        self.chat = self.client.chats.create(
            model=self.model,
            config=self.config,
        )
        self.action_log: list[str] = []

    def enviar_mensagem(self, mensagem: str) -> str:
        """Envia uma mensagem ao agente e retorna a resposta final."""
        self.action_log.clear()

        response = self.chat.send_message(mensagem)

        # Registar as ferramentas que foram chamadas automaticamente
        if hasattr(self.chat, '_curated_history'):
            for content in self.chat._curated_history:
                if content.parts:
                    for part in content.parts:
                        if part.function_call:
                            fc = part.function_call
                            self.action_log.append(
                                f"🔧 **{fc.name}** chamada com: `{dict(fc.args) if fc.args else {}}`"
                            )
                        if part.function_response:
                            fr = part.function_response
                            self.action_log.append(
                                f"✅ **{fr.name}** retornou resultado"
                            )

        return response.text if response.text else "⚠️ O agente não retornou texto."

    def obter_historico(self) -> list[dict]:
        """Retorna o histórico do chat formatado."""
        historico = []
        if hasattr(self.chat, '_curated_history'):
            for content in self.chat._curated_history:
                if content.parts:
                    for part in content.parts:
                        if part.text:
                            historico.append({
                                "role": content.role,
                                "text": part.text,
                            })
        return historico
