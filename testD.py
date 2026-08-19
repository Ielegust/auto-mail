import requests

data = "https://overpass-api.de/api/interpreter"

import os
import smtplib
import time

from dotenv import load_dotenv
from email.message import EmailMessage
from openai import OpenAI
from openpyxl import load_workbook


load_dotenv()


EMAIL_ADDRESS = "gudeadpool23@gmail.com"
EMAIL_APP_PASSWORD = "nupl vgtw crqr tfec"
NVIDIA_API_KEY = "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"

ARQUIVO_EXCEL = "Lids.xlsx"
NOME_PLANILHA = "Comercios"

# True apenas mostra os e-mails.
# False envia os e-mails de verdade.
TEST_MODE = False

# Limite inicial para você testar.
MAX_EMAILS = 10


client = OpenAI(
    base_url="https://integrate.api.nvidia.com/v1",
    api_key=NVIDIA_API_KEY,
)


def carregar_leads():
    workbook = load_workbook(
        ARQUIVO_EXCEL,
        data_only=True
    )

    pagina = workbook[NOME_PLANILHA]
    leads = []

    # Começa na linha 2 para ignorar os títulos
    for numero_linha in range(2, pagina.max_row + 1):

        nome = pagina.cell(
            row=numero_linha,
            column=1  # Coluna A
        ).value

        email = pagina.cell(
            row=numero_linha,
            column=5  # Coluna E
        ).value

        if email is None:
            continue

        email = str(email).strip()

        if "@" not in email or "." not in email:
            print(
                f"Linha {numero_linha} ignorada: "
                f"e-mail inválido: {email}"
            )
            continue

        if nome is None:
            nome = "Estabelecimento"
        else:
            nome = str(nome).strip()

        leads.append(
            {
                "nome": nome,
                "email": email,
                "linha": numero_linha,
            }
        )

    return leads


def formatar_dados_lead(dados):
    linhas = []

    for campo, valor in dados.items():
        linhas.append(f"{campo}: {valor}")

    return "\n".join(linhas)


def gerar_email_personalizado(nome_comercio):
    prompt = f"""
Crie um e-mail comercial personalizado para o seguinte comércio:

Nome do comércio: {nome_comercio}

Meu serviço:
- criação de sites profissionais;
- landing pages;
- sites responsivos para celular;
- páginas para apresentar produtos e serviços.
  
Regras:
- escreva exclusivamente em português brasileiro;
- seja curto, educado e natural;
- mencione o nome do comércio;
- utilize somente as informações fornecidas;
- nunca diga que acompanha, conhece, visitou ou analisou o comércio;
- não afirme ter visto o trabalho ou os produtos;
- não invente preços, serviços, localização ou características;
- não faça promessas de resultados;
- não utilize palavras em inglês;
- não coloque campos como [Seu Nome];
- finalize assinando como Iele Gustavo;
- termine perguntando se o comercio gostaria que eu fizesse uma demonstração de website personalizado para eles sem compromisso;
- não use markdown;
- não use emojis;
- Faça um e-mail completamente personalizado para essa empresa/comercio;

Responda exatamente neste formato:

ASSUNTO: assunto do e-mail
CORPO:
corpo completo do e-mail
"""

    resposta = client.chat.completions.create(
        model="z-ai/glm-5.2",
        messages=[
            {
                "role": "system",
                "content": (
                    "Você escreve e-mails comerciais "
                    "curtos e personalizados."
                ),
            },
            {
                "role": "user",
                "content": prompt,
            },
        ],
        temperature=0.7,
        max_tokens=500,
    )

    texto = resposta.choices[0].message.content

    if not texto:
        raise ValueError("A IA retornou uma resposta vazia.")

    texto = texto.strip()

    if "CORPO:" not in texto:
        raise ValueError(
            f"Formato inesperado:\n{texto}"
        )

    parte_assunto, corpo = texto.split("CORPO:", 1)

    assunto = parte_assunto.replace(
        "ASSUNTO:",
        ""
    ).strip()

    corpo = corpo.strip()

    return assunto, corpo

def send_email(recipient, subject, body):
    message = EmailMessage()

    message["From"] = EMAIL_ADDRESS
    message["To"] = recipient
    message["Subject"] = subject

    message.set_content(body)

    with smtplib.SMTP_SSL(
        "smtp.gmail.com",
        465,
        timeout=30,
    ) as smtp:
        smtp.login(
            EMAIL_ADDRESS,
            EMAIL_APP_PASSWORD,
        )

        smtp.send_message(message)

    print(f"E-mail enviado para {recipient}!")

def gerar_com_tentativas(dados, tentativas=3):
    for tentativa in range(1, tentativas + 1):
        try:
            return gerar_email_personalizado(dados)

        except Exception as erro:
            print(
                f"Erro na IA, tentativa "
                f"{tentativa}/{tentativas}: {erro}"
            )

            if tentativa < tentativas:
                espera = tentativa * 10
                time.sleep(espera)

    raise RuntimeError("A IA falhou após várias tentativas.")

def main():
    leads = carregar_leads()

    print(f"{len(leads)} leads encontrados.")

    leads = leads[:MAX_EMAILS]

    for numero, lead in enumerate(leads, start=1):
        nome = lead["nome"]
        email = lead["email"]

        print("\n" + "=" * 60)
        print(f"Lead {numero}/{len(leads)}")
        print(f"Comércio: {nome}")
        print(f"E-mail: {email}")

        try:
            assunto, corpo = gerar_email_personalizado(nome)

            print(f"\nAssunto: {assunto}")
            print("\nCorpo:")
            print(corpo)

            if TEST_MODE:
                print("\nMODO DE TESTE: e-mail não enviado.")
            else:
                send_email(
                    recipient=email,
                    subject=assunto,
                    body=corpo,
                )

                time.sleep(15)

        
        except Exception as erro:
            print(f"Erro com {nome}: {erro}")


if __name__ == "__main__":
    main()