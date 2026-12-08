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

# transformaciones para ONU
def transformar_sujeto_onu(registro, tipo):

    primer_nombre = obtener_texto(registro, "FIRST_NAME")
    segundo_nombre = obtener_texto(registro, "SECOND_NAME")
    tercer_nombre = obtener_texto(registro, "THIRD_NAME")
    cuarto_nombre = obtener_texto(registro, "FOURTH_NAME")

    nombre_completo = unir_nombres(
        primer_nombre,
        segundo_nombre,
        tercer_nombre,
        cuarto_nombre
    )

    sujeto = {
        "fuente": "ONU",
        "id_origen": obtener_texto(registro, "DATAID"),
        "tipo_sujeto": homologar_tipo(tipo),
        "primer_nombre": primer_nombre,
        "segundo_nombre": segundo_nombre,
        "tercer_nombre": tercer_nombre,
        "cuarto_nombre": cuarto_nombre,
        "apellido": None,
        "nombre_completo": normalizar_nombre(nombre_completo),
        "nombre_original": obtener_texto(
            registro, "NAME_ORIGINAL_SCRIPT"
        ),
        "tipo_original": tipo,
        "referencia": obtener_texto(
            registro, "REFERENCE_NUMBER"
        ),
        "fecha_inclusion": convertir_fecha(
            obtener_texto(registro, "LISTED_ON")
        ),
        "comentarios": obtener_texto(
            registro, "COMMENTS1"
        )
    }

    return sujeto