from datetime import datetime


def limpiar_texto(valor):

    if valor is None:
        return None

    valor = " ".join(valor.split())

    return valor if valor else None


def obtener_texto(elemento, campo):

    return limpiar_texto(elemento.findtext(campo))


def unir_nombres(*nombres):

    partes = []

    for nombre in nombres:

        nombre = limpiar_texto(nombre)

        if nombre:
            partes.append(nombre)

    return " ".join(partes) if partes else None


def normalizar_nombre(nombre):

    nombre = limpiar_texto(nombre)

    if nombre:
        return nombre.upper()

    return None


def homologar_tipo(tipo):

    equivalencias = {
        "INDIVIDUAL": "INDIVIDUO",
        "ENTITY": "ENTIDAD",
        "VESSEL": "EMBARCACION",
        "AIRCRAFT": "AERONAVE"
    }

    tipo = normalizar_nombre(tipo)

    return equivalencias.get(tipo, tipo)


def convertir_fecha(valor):

    valor = limpiar_texto(valor)

    if not valor:
        return None

    formatos = [
        "%Y-%m-%d",
        "%d %b %Y",
        "%d %B %Y"
    ]

    for formato in formatos:

        try:
            return datetime.strptime(valor, formato).date()

        except ValueError:
            continue

    return None