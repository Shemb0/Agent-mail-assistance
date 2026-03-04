from google_auth_oauthlib.flow import InstalledAppFlow # nos permite crear el flujo de authenticacion con agentes externos
from google.oauth2.credentials import Credentials # clase que nos permite obtener las credenciales del ususario que inicie sesion pero una vez que los datos hayan sido guardados en un archivo
from google.auth.transport.requests import Request # esto nos permite hacer un request al token que se haya expirado
from googleapiclient.discovery import build #nos permite construir e interacturar con gmail
import os
import base64
import datetime
from ..state import Email
from bs4 import BeautifulSoup
from dotenv import load_dotenv

load_dotenv()



SCOPES=os.getenv("SCOPES")

def get_gmail_service():# making connection with gmail api
    creds = None
    if os.path.exists("token.json"):
        creds = Credentials.from_authorized_user_file("token.json",SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(Request())
        else:
            flow = InstalledAppFlow.from_client_secrets_file("credential.json",SCOPES)
            creds = flow.run_local_server(port=0)
        with open("token.json", "w") as token:
            token.write(creds.to_json())
    return build("gmail","v1", credentials=creds)

def clean_html(html: str) -> str:
    """Convierte HTML en texto limpio."""
    soup = BeautifulSoup(html, "html.parser")
    return soup.get_text(separator="\n", strip=True)


def extract_body(payload) -> str:
    """Extrae y limpia el cuerpo del email desde el payload de Gmail."""
    # 1. Buscar partes MIME
    if "parts" in payload:
        for part in payload["parts"]:
            mime = part.get("mimeType", "")
            data = part.get("body", {}).get("data", "")

            if not data:
                continue

            try:
                decoded = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
            except Exception:
                continue

            # Preferir texto plano
            if mime == "text/plain":
                return decoded

            # Si es HTML, limpiarlo
            if mime == "text/html":
                return clean_html(decoded)

    # 2. Si no hay parts, intentar body directo
    data = payload.get("body", {}).get("data", "")
    if data:
        try:
            decoded = base64.urlsafe_b64decode(data).decode("utf-8", errors="ignore")
            return clean_html(decoded)
        except Exception:
            return ""

    return ""


def parse_email_message(message) -> Email:
    """Parsea un email de Gmail API y devuelve un Email limpio."""
    headers_list = message.get('payload', {}).get('headers', [])
    headers = {h['name'].lower(): h['value'] for h in headers_list}

    subject = headers.get('subject', 'No Subject')
    sender = headers.get('from', 'No Sender')
    date = headers.get('date', 'No Date')
    message_id = headers.get('message-id', '')
    references = headers.get('references', '')

    payload = message.get('payload', {})
    body = extract_body(payload)

    return Email(
        id=message["id"],
        subject=subject,
        sender=sender,
        date=date,
        body=body,
        message_id=message_id,
        references=references,
        thread_id=message['threadId']
    )


def get_most_recent_email() -> Email | str:
    service = get_gmail_service()
    today = datetime.datetime.now().date()
    query = f'after:{today.strftime("%Y/%m/%d")}' # after:18/07/2025
    try:
        results = service.users().messages().list(userId='me', q=query, maxResults=1).execute()
        email_message_data = results.get('messages', [])[0]
        if not email_message_data:
            return ""
        message = service.users().messages().get(userId='me', id=email_message_data['id']).execute()
        return parse_email_message(message=message)
    except Exception as error:
        print(f'An error occurred: {error}')
        return ""