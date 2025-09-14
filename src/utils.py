#gmail
from email.message import EmailMessage
import smtplib
import uuid
import os
import logging
from pathlib import Path

##google sheets
import pandas as pd
import pygsheets
from time import sleep
import json

##whatsapp 
from heyoo import WhatsApp

#openai
from openai import OpenAI

##Get API key
from dotenv import load_dotenv
load_dotenv()

##credentials
APP_PASSWORD_GMAIL=os.getenv("APP_PASSWORD_GMAIL")
CORREO_REMITENTE=os.getenv("EMAIL_REMITENTE")
OPENAI_API_KEY=os.getenv("OPENAI_API_KEY")
WHATSAPP_API_TOKEN=os.getenv("WHATSAPP_API_TOKEN")
PHONE_NUMBER_ID=os.getenv("PHONE_NUMBER_ID")
GOOGLE_SHEETS_ID=os.getenv("GOOGLE_SHEETS_ID")
GOOGLE_SERVICE_ACCOUNT=os.getenv("GOOGLE_SERVICE_ACCOUNT", "service-account.json")
GOOGLE_SHEET_NAME=os.getenv("GOOGLE_SHEET_NAME", "Interesados")
SMTP_SERVER=os.getenv("SMTP_SERVER", "smtp.gmail.com")

# Validate required environment variables
required_vars = [
    "APP_PASSWORD_GMAIL", "CORREO_REMITENTE", "OPENAI_API_KEY",
    "WHATSAPP_API_TOKEN", "PHONE_NUMBER_ID", "GOOGLE_SHEETS_ID"
]
for var in required_vars:
    if not os.getenv(var):
        raise ValueError(f"{var} environment variable not set")

# Validate service account file exists
service_account_path = os.path.join(Path(__file__).parent, GOOGLE_SERVICE_ACCOUNT)
if not os.path.exists(service_account_path):
    raise ValueError(f"Service account file not found: {service_account_path}")

client = OpenAI(api_key=OPENAI_API_KEY)

def enviar_correo(nombre_lead,correo_lead,mensaje_para_lead):
    try:
        remitente = CORREO_REMITENTE
        destinatario = correo_lead
        mensaje = mensaje_para_lead

        email = EmailMessage()
        email["From"] = remitente
        email["To"] = destinatario
        email["Subject"] = "Important Message from L4BT Bank for you " + nombre_lead
        email.set_content(mensaje)
        smtp = smtplib.SMTP_SSL(SMTP_SERVER)
        smtp.login(remitente, APP_PASSWORD_GMAIL)
        smtp.sendmail(remitente, destinatario, email.as_string())
        smtp.quit()
        return True
    except Exception as e:
        logging.error(f"Error sending email: {e}")
        return False

def registrar_google_sheets(nombre,correo,programa):
    try:
        sheet_id=GOOGLE_SHEETS_ID
        sheet_name=GOOGLE_SHEET_NAME
        url=f"https://docs.google.com/spreadsheets/d/{sheet_id}/gviz/tq?tqx=out:csv&sheet={sheet_name}"

        df=pd.read_csv(url)
        df.loc[len(df.index)] = [str(uuid.uuid4()),nombre,correo,programa]

        gc = pygsheets.authorize(service_file=service_account_path)
        sh = gc.open_by_url(url)
        wks = sh[0]
        wks.set_dataframe(df,(1,1))
        return True
    except Exception as e:
        logging.error(f"Error registering in Google Sheets: {e}")
        return False

def enviar_whatsapp(numero_whatsapp_asesor,mensaje_asesor):
    try:
        messenger = WhatsApp(WHATSAPP_API_TOKEN,
                        phone_number_id=PHONE_NUMBER_ID)
        messenger.send_message(mensaje_asesor, numero_whatsapp_asesor)
        return True
    except Exception as e:
        logging.error(f"Error sending WhatsApp: {e}")
        return False

def run_excecuter(run):
    while True:
        run_status=client.beta.threads.runs.retrieve(
            thread_id=run.thread_id,
            run_id=run.id
        )

        if run_status.status =="completed":
            logging.info("Action completed")
            break

        elif run_status.status=="requires_action":
            list_of_actions=run_status.required_action.submit_tool_outputs.tool_calls
            tools_output_list=[]

            for accion in list_of_actions:
                if accion.function.name =="registrar_google_sheets":
                    argumentos=json.loads(accion.function.arguments)
                    interesado_agregado=registrar_google_sheets(
                        argumentos["nombre_lead"],
                        argumentos["correo_lead"],
                        argumentos["producto_de_interes"]
                    )
                    tools_output_list.append({
                        "tool_call_id": accion.id,
                        "output": str(interesado_agregado)
                    })

                elif accion.function.name =="enviar_correo":
                    argumentos=json.loads(accion.function.arguments)
                    correo_enviado=enviar_correo(
                        argumentos["nombre_lead"],
                        argumentos["correo_lead"],
                        argumentos["mensaje_para_lead"]
                    )
                    tools_output_list.append({
                        "tool_call_id": accion.id,
                        "output": str(correo_enviado)
                    })

                elif accion.function.name =="enviar_whatsapp":
                    argumentos=json.loads(accion.function.arguments)
                    whatsapp_enviado=enviar_whatsapp(
                        numero_whatsapp_asesor=argumentos["numero_whatsapp_asesor"],
                        mensaje_asesor=argumentos["mensaje_asesor"]
                    )
                    tools_output_list.append({
                        "tool_call_id": accion.id,
                        "output": str(whatsapp_enviado)
                    })

                else:
                    return "Action not found"

            client.beta.threads.runs.submit_tool_outputs(
                thread_id=run.thread_id,
                run_id=run.id,
                tool_outputs=tools_output_list
            )

        else:
            sleep(3)