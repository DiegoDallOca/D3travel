"""
Agendador — roda o agente todo dia no horário configurado.
Execute com: python scheduler.py
"""

import schedule
import time
import asyncio
import os
from agente import executar_agente

# Horário de envio diário (formato 24h)
HORARIO = os.environ.get("HORARIO_ENVIO", "08:00")


def job():
    asyncio.run(executar_agente())


print(f"⏰ Agendador ativo — relatório diário às {HORARIO}")
print("   Pressione Ctrl+C para parar.\n")

schedule.every().day.at(HORARIO).do(job)

# Executa imediatamente na primeira vez (opcional)
# job()

while True:
    schedule.run_pending()
    time.sleep(30)
