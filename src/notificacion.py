import smtplib
import ssl
import os
from dotenv import load_dotenv
from email.message import EmailMessage

load_dotenv()

def enviar_correo(estado, asunto, cuerpo):
    usuario = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    destinatario = os.getenv("SMTP_DESTINATARIO")
    host = os.getenv("SMTP_HOST")
    puerto = int(os.getenv("SMTP_PORT"))

    mensaje = EmailMessage()
    mensaje["From"] = usuario
    mensaje["To"] = destinatario
    mensaje["Subject"] = asunto
    mensaje.set_content(cuerpo)

    with smtplib.SMTP(host, puerto, timeout=30) as servidor:
        servidor.starttls(context=ssl.create_default_context())
        servidor.login(usuario, password)
        servidor.send_message(mensaje)

    print("correo enviado")

if __name__ == "__main__":
    enviar_correo("Prueba", "Este correo se envio desde Python")