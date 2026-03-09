"""
Agente de Monitoramento de Milhas e Pontos
- Promoções de transferência Livelo → Azul / LATAM
- Promoções de emissão Azul Fidelidade e LATAM Pass
- Parceiros Livelo com acúmulo > 4 pts/R$
Entrega: Telegram
"""

import os
import asyncio
import httpx
from datetime import datetime
from anthropic import Anthropic

# ─── Configurações ────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY = os.environ.get("ANTHROPIC_API_KEY", "")
TELEGRAM_TOKEN    = os.environ.get("TELEGRAM_TOKEN", "")
TELEGRAM_CHAT_ID  = os.environ.get("TELEGRAM_CHAT_ID", "")

client = Anthropic(api_key=ANTHROPIC_API_KEY)


# ─── Busca web via Claude com web_search tool ─────────────────────────────────
def buscar_com_claude(query: str, instrucao_extra: str = "") -> str:
    """Usa o Claude com web_search para buscar informações atualizadas."""
    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=1500,
        tools=[{"type": "web_search_20250305", "name": "web_search"}],
        messages=[{
            "role": "user",
            "content": f"""Busque na web: {query}

Hoje é {datetime.now().strftime('%d/%m/%Y')}.
Foque em resultados dos últimos 7 dias.
{instrucao_extra}

Retorne APENAS as informações encontradas, de forma objetiva e em português.
Se não encontrar nada relevante recente, diga "Nenhuma promoção encontrada no momento."
"""
        }]
    )

    # Extrai o texto final da resposta
    resultado = ""
    for block in response.content:
        if block.type == "text":
            resultado += block.text

    return resultado.strip() or "Nenhuma promoção encontrada no momento."


# ─── Análise e formatação final pelo Claude ───────────────────────────────────
def formatar_relatorio(dados: dict) -> str:
    """Claude consolida tudo num relatório bonito para o Telegram."""
    prompt = f"""Você é um assistente especialista em milhas e pontos no Brasil.

Abaixo estão os dados coletados hoje ({datetime.now().strftime('%d/%m/%Y')}) por um agente de monitoramento.
Formate um relatório claro e útil para envio via Telegram.

Use emojis para facilitar a leitura. Use negrito com *asteriscos* (formato Telegram).
Seja conciso mas completo. Inclua os links quando disponíveis.
Separe bem cada seção com linha em branco.

═══ DADOS COLETADOS ═══

1. TRANSFERÊNCIA LIVELO → AZUL:
{dados['transferencia_azul']}

2. TRANSFERÊNCIA LIVELO → LATAM:
{dados['transferencia_latam']}

3. PROMOÇÕES EMISSÃO AZUL FIDELIDADE:
{dados['emissao_azul']}

4. PROMOÇÕES EMISSÃO LATAM PASS:
{dados['emissao_latam']}

5. PARCEIROS LIVELO (acúmulo > 4 pts/R$):
{dados['parceiros_livelo']}

═══════════════════════

Formate o relatório final agora. Comece com um cabeçalho como:
*🔍 Relatório de Milhas — {datetime.now().strftime('%d/%m/%Y')}*
"""

    response = client.messages.create(
        model="claude-sonnet-4-20250514",
        max_tokens=2000,
        messages=[{"role": "user", "content": prompt}]
    )

    return response.content[0].text


# ─── Envio para o Telegram ────────────────────────────────────────────────────
async def enviar_telegram(mensagem: str):
    """Envia mensagem para o Telegram. Divide se for muito longa."""
    url = f"https://api.telegram.org/bot{TELEGRAM_TOKEN}/sendMessage"

    # Telegram tem limite de 4096 chars por mensagem
    partes = [mensagem[i:i+4000] for i in range(0, len(mensagem), 4000)]

    async with httpx.AsyncClient() as http:
        for parte in partes:
            payload = {
                "chat_id": TELEGRAM_CHAT_ID,
                "text": parte,
                "parse_mode": "Markdown",
                "disable_web_page_preview": True
            }
            resp = await http.post(url, json=payload)
            if resp.status_code != 200:
                print(f"❌ Erro Telegram: {resp.text}")
            else:
                print(f"✅ Mensagem enviada ({len(parte)} chars)")
            await asyncio.sleep(0.5)


# ─── Coleta de dados ──────────────────────────────────────────────────────────
def coletar_dados() -> dict:
    print("🔍 Buscando promoções de transferência Livelo → Azul...")
    transferencia_azul = buscar_com_claude(
        query="promoção bônus transferência pontos Livelo para Azul Fidelidade 2025",
        instrucao_extra="Busque em sites como Melhores Destinos, Passageiro de Primeira, Pontos pra Voar, e no próprio site da Livelo. Informe o percentual de bônus, prazo e link se disponível."
    )

    print("🔍 Buscando promoções de transferência Livelo → LATAM...")
    transferencia_latam = buscar_com_claude(
        query="promoção bônus transferência pontos Livelo para LATAM Pass 2025",
        instrucao_extra="Busque em sites como Melhores Destinos, Passageiro de Primeira, Pontos pra Voar, e no próprio site da Livelo. Informe o percentual de bônus, prazo e link se disponível."
    )

    print("🔍 Buscando promoções de emissão Azul Fidelidade...")
    emissao_azul = buscar_com_claude(
        query="promoção emissão passagem aérea Azul Fidelidade TudoAzul milhas 2025",
        instrucao_extra="Inclua promoções de parceiros da Azul também (TAP, United, etc). Informe rotas, desconto em milhas, prazo e link."
    )

    print("🔍 Buscando promoções de emissão LATAM Pass...")
    emissao_latam = buscar_com_claude(
        query="promoção emissão passagem aérea LATAM Pass pontos 2025",
        instrucao_extra="Inclua promoções de parceiros da LATAM também (Iberia, Air France, etc). Informe rotas, desconto em pontos, prazo e link."
    )

    print("🔍 Buscando parceiros Livelo com acúmulo > 4 pts/R$...")
    parceiros_livelo = buscar_com_claude(
        query="parceiros Livelo acúmulo pontos por real compras online loja 2025 tabela",
        instrucao_extra="""Liste APENAS os parceiros que oferecem MAIS DE 4 pontos Livelo por real gasto.
Organize por categoria (Varejo, Farmácias, Supermercados, etc).
Busque no site livelo.com.br/ganhe-pontos/compras-online e em blogs especializados."""
    )

    return {
        "transferencia_azul":  transferencia_azul,
        "transferencia_latam": transferencia_latam,
        "emissao_azul":        emissao_azul,
        "emissao_latam":       emissao_latam,
        "parceiros_livelo":    parceiros_livelo,
    }


# ─── Fluxo principal ──────────────────────────────────────────────────────────
async def executar_agente():
    print(f"\n{'='*50}")
    print(f"🚀 Agente iniciado em {datetime.now().strftime('%d/%m/%Y %H:%M')}")
    print(f"{'='*50}\n")

    try:
        # 1. Coleta dados
        dados = coletar_dados()

        # 2. Formata relatório
        print("\n📝 Formatando relatório...")
        relatorio = formatar_relatorio(dados)

        # 3. Envia para Telegram
        print("\n📤 Enviando para o Telegram...")
        await enviar_telegram(relatorio)

        print("\n✅ Agente finalizado com sucesso!")

    except Exception as e:
        erro_msg = f"❌ *Erro no Agente de Milhas*\n\n`{str(e)}`"
        print(f"\n{erro_msg}")
        try:
            await enviar_telegram(erro_msg)
        except:
            pass


if __name__ == "__main__":
    asyncio.run(executar_agente())
