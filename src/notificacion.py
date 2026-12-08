import smtplib
import ssl
import os

from datetime import datetime
from dotenv import load_dotenv
from email.message import EmailMessage
from html import escape

load_dotenv()


def enviar_correo(estado, asunto, cuerpo):

    usuario = os.getenv("SMTP_USER")
    password = os.getenv("SMTP_PASSWORD")
    destinatario = os.getenv("SMTP_DESTINATARIO")
    host = os.getenv("SMTP_HOST")
    puerto = int(os.getenv("SMTP_PORT"))

    fecha = datetime.now().strftime("%d/%m/%Y %H:%M:%S")

    estado = estado.strip().upper()

    # Definir diseño según el estado
    if estado == "EXITOSO":

        color = "#166534"
        titulo = "Ejecución exitosa"

        descripcion = (
            "El proceso ETL de las listas ONU y OFAC "
            "ha finalizado correctamente."
        )

    elif estado == "ERROR" or estado == "FAIL":

        color = "#991b1b"
        titulo = "Error de ejecución"

        descripcion = (
            "Se ha producido un error durante "
            "la ejecución del proceso ETL."
        )

    else:

        color = "#1E40AF"
        titulo = "Notificación del proceso ETL"
        descripcion = "Información general de ejecución."

    # Construir el cuerpo HTML
    cuerpo_html = f"""
    <html>
        <body style="font-family: Arial; color: #333333;">

            <div style="max-width: 650px; margin: auto;
                        border: 1px solid #dddddd;">

                <div style="background-color: {color};
                            color: white; padding: 25px;">

                    <h3>ETL ONU - OFAC</h3>

                    <h1>{titulo}</h1>

                </div>

                <div style="padding: 25px;">

                    <p>{descripcion}</p>

                    <p><b>Estado:</b> {escape(estado)}</p>

                    <p><b>Fecha:</b> {fecha}</p>

                    <hr>

                    <h3>Detalle de ejecución</h3>

                    {cuerpo}

                </div>

                <div style="background-color: #eeeeee;
                            padding: 15px;
                            text-align: center;">

                    <small>
                        Notificación automática |
                        Pipeline ETL ONU - OFAC
                    </small>

                </div>

            </div>

        </body>
    </html>
    """

    mensaje = EmailMessage()

    mensaje["From"] = usuario
    mensaje["To"] = destinatario
    mensaje["Subject"] = asunto

    mensaje.set_content(f"{titulo}\n{descripcion}\nFecha: {fecha}")

    mensaje.add_alternative(
        cuerpo_html,
        subtype="html"
    )

    with smtplib.SMTP(host, puerto, timeout=30) as servidor:

        servidor.starttls(
            context=ssl.create_default_context()
        )

        servidor.login(usuario, password)

        servidor.send_message(mensaje)

    print("Correo enviado correctamente")

if __name__ == "__main__":
    enviar_correo(
        "EXITOSO",
        "ETL ONU - OFAC | Ejecución exitosa",
        """
        <p>El proceso terminó correctamente.</p>
        <p>Registros extraídos: 20575</p>
        <p>Registros cargados: 20575</p>
        <p>Registros rechazados: 0</p>
        """
    )