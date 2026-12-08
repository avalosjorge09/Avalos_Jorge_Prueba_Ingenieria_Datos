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


def transformar_sujeto_ofac(registro):

    primer_nombre = obtener_texto(registro, "firstName")
    apellido = obtener_texto(registro, "lastName")
    tipo = obtener_texto(registro, "sdnType")

    nombre_completo = unir_nombres(
        primer_nombre,
        apellido
    )

    sujeto = {
        "fuente": "OFAC",
        "id_origen": obtener_texto(registro, "uid"),
        "tipo_sujeto": homologar_tipo(tipo),
        "primer_nombre": primer_nombre,
        "segundo_nombre": None,
        "tercer_nombre": None,
        "cuarto_nombre": None,
        "apellido": apellido if tipo == "Individual" else None,
        "nombre_completo": normalizar_nombre(nombre_completo),
        "nombre_original": None,
        "tipo_original": tipo,
        "referencia": None,
        "fecha_inclusion": None,
        "comentarios": obtener_texto(
            registro, "remarks"
        )
    }

    return sujeto

def validar_sujeto(sujeto):

    if not sujeto["id_origen"]:
        return "Identificador ausente"

    if not sujeto["nombre_completo"]:
        return "Nombre ausente"

    if sujeto["tipo_sujeto"] not in [
        "INDIVIDUO",
        "ENTIDAD",
        "EMBARCACION",
        "AERONAVE"
    ]:
        return "Tipo de sujeto no reconocido"

    return None


def transformar_sujetos(individuos, entidades, registros_ofac):

    candidatos = []
    validos = []
    rechazados = []

    for registro in individuos:
        candidatos.append(
            transformar_sujeto_onu(registro, "INDIVIDUAL")
        )

    for registro in entidades:
        candidatos.append(
            transformar_sujeto_onu(registro, "ENTITY")
        )

    for registro in registros_ofac:
        candidatos.append(
            transformar_sujeto_ofac(registro)
        )

    identificadores = {}

    for sujeto in candidatos:

        error = validar_sujeto(sujeto)

        clave = (
            sujeto["fuente"],
            sujeto["id_origen"]
        )

        if not error and clave in identificadores:

            if identificadores[clave] == sujeto:
                error = "Registro principal duplicado"
            else:
                error = "Identificador con datos diferentes"

        if error:

            rechazados.append({
                "fuente": sujeto["fuente"],
                "id_origen": sujeto["id_origen"],
                "motivo": error
            })

        else:

            identificadores[clave] = sujeto
            validos.append(sujeto)

    return validos, rechazados

def transformar_alias(registro, fuente):

    resultados = []

    if fuente == "ONU":

        ruta = "INDIVIDUAL_ALIAS"

        if registro.tag == "ENTITY":
            ruta = "ENTITY_ALIAS"

        for elemento in registro.findall(ruta):

            resultados.append({
                "id_origen": None,
                "nombre_alias": normalizar_nombre(
                    obtener_texto(elemento, "ALIAS_NAME")
                ),
                "tipo_alias": None,
                "calidad": obtener_texto(elemento, "QUALITY"),
                "notas": obtener_texto(elemento, "NOTE")
            })

    else:

        for elemento in registro.findall("akaList/aka"):

            nombre = unir_nombres(
                obtener_texto(elemento, "firstName"),
                obtener_texto(elemento, "lastName")
            )

            resultados.append({
                "id_origen": obtener_texto(elemento, "uid"),
                "nombre_alias": normalizar_nombre(nombre),
                "tipo_alias": obtener_texto(elemento, "type"),
                "calidad": obtener_texto(elemento, "category"),
                "notas": None
            })

    return resultados

def transformar_direcciones(registro, fuente):

    resultados = []

    if fuente == "ONU":

        ruta = "INDIVIDUAL_ADDRESS"

        if registro.tag == "ENTITY":
            ruta = "ENTITY_ADDRESS"

        for elemento in registro.findall(ruta):

            resultados.append({
                "pais": normalizar_nombre(
                    obtener_texto(elemento, "COUNTRY")
                ),
                "ciudad": obtener_texto(elemento, "CITY"),
                "estado_provincia": obtener_texto(
                    elemento, "STATE_PROVINCE"
                ),
                "direccion": obtener_texto(elemento, "STREET"),
                "codigo_postal": obtener_texto(
                    elemento, "ZIP_CODE"
                ),
                "notas": obtener_texto(elemento, "NOTE")
            })

    else:

        for elemento in registro.findall("addressList/address"):

            direccion = unir_nombres(
                obtener_texto(elemento, "address1"),
                obtener_texto(elemento, "address2"),
                obtener_texto(elemento, "address3")
            )

            resultados.append({
                "pais": normalizar_nombre(
                    obtener_texto(elemento, "country")
                ),
                "ciudad": obtener_texto(elemento, "city"),
                "estado_provincia": obtener_texto(
                    elemento, "stateOrProvince"
                ),
                "direccion": direccion,
                "codigo_postal": obtener_texto(
                    elemento, "postalCode"
                ),
                "notas": None
            })

    return resultados

def transformar_nacionalidades(registro, fuente):

    resultados = []

    if fuente == "ONU":

        for elemento in registro.findall("NATIONALITY/VALUE"):

            resultados.append({
                "pais": normalizar_nombre(elemento.text),
                "tipo_relacion": "NACIONALIDAD"
            })

    else:

        for elemento in registro.findall(
            "nationalityList/nationality"
        ):

            resultados.append({
                "pais": normalizar_nombre(
                    obtener_texto(elemento, "country")
                ),
                "tipo_relacion": "NACIONALIDAD"
            })

        for elemento in registro.findall(
            "citizenshipList/citizenship"
        ):

            resultados.append({
                "pais": normalizar_nombre(
                    obtener_texto(elemento, "country")
                ),
                "tipo_relacion": "CIUDADANIA"
            })

    return resultados

def convertir_anio(valor):
    valor = limpiar_texto(valor)

    if valor and valor.isdigit() and len(valor) == 4:
        anio = int(valor)

        if 1 <= anio <= datetime.now().year:
            return anio
        
    return None

def transformar_fechas_nacimiento(registro, fuente):

    resultados = []

    if fuente == "ONU":

        for elemento in registro.findall(
            "INDIVIDUAL_DATE_OF_BIRTH"
        ):

            fecha = obtener_texto(elemento, "DATE")
            anio = obtener_texto(elemento, "YEAR")
            desde = obtener_texto(elemento, "FROM_YEAR")
            hasta = obtener_texto(elemento, "TO_YEAR")

            resultados.append({
                "fecha_original": unir_nombres(
                    fecha, anio, desde, hasta
                ),
                "fecha_exacta": convertir_fecha(fecha),
                "anio": convertir_anio(anio),
                "desde_anio": convertir_anio(desde),
                "hasta_anio": convertir_anio(hasta),
                "tipo_fecha": obtener_texto(
                    elemento, "TYPE_OF_DATE"
                ),
                "notas": obtener_texto(elemento, "NOTE")
            })

    else:

        for elemento in registro.findall(
            "dateOfBirthList/dateOfBirthItem"
        ):

            fecha = obtener_texto(elemento, "dateOfBirth")

            fecha_exacta = convertir_fecha(fecha)
            anio = convertir_anio(fecha)

            if fecha_exacta:
                tipo = "EXACTA"

            elif anio:
                tipo = "ANIO"

            else:
                tipo = "NO_INTERPRETADA"

            resultados.append({
                "fecha_original": fecha,
                "fecha_exacta": fecha_exacta,
                "anio": anio,
                "desde_anio": None,
                "hasta_anio": None,
                "tipo_fecha": tipo,
                "notas": None
            })

    return resultados

def transformar_programas(registro, fuente):

    resultados = []

    if fuente == "ONU":

        programa = obtener_texto(registro, "UN_LIST_TYPE")

        resultados.append({
            "programa": programa
        })

    else:

        for elemento in registro.findall("programList/program"):

            resultados.append({
                "programa": limpiar_texto(elemento.text)
            })

    return resultados

def validar_relacionados(datos, tabla):

    if tabla == "alias":
        return bool(datos["nombre_alias"])

    if tabla == "nacionalidades":
        return bool(datos["pais"])

    if tabla == "programas":
        return bool(datos["programa"])

    if tabla == "direcciones":
        return any(datos.values())

    if tabla == "fechas_nacimiento":

        desde = datos["desde_anio"]
        hasta = datos["hasta_anio"]

        if desde and hasta and desde > hasta:
            return False

        fecha = datos["fecha_exacta"]

        if fecha and fecha > datetime.now().date():
            return False

        return any([
            datos["fecha_original"],
            fecha,
            datos["anio"],
            desde,
            hasta,
            datos["notas"]
        ])

    return False

def transformar_relacionados(
    individuos,
    entidades,
    registros_ofac,
    sujetos
):

    claves_validas = {
        (sujeto["fuente"], sujeto["id_origen"])
        for sujeto in sujetos
    }

    resultados = {
        "alias": [],
        "direcciones": [],
        "nacionalidades": [],
        "fechas_nacimiento": [],
        "programas": []
    }

    rechazados = []
    procesados = set()

    grupos = [
        ("ONU", individuos),
        ("ONU", entidades),
        ("OFAC", registros_ofac)
    ]

    for fuente, registros in grupos:

        for registro in registros:

            campo_id = "DATAID" if fuente == "ONU" else "uid"

            id_origen = obtener_texto(registro, campo_id)

            clave = (fuente, id_origen)

            if fuente == "ONU":
                candidato = transformar_sujeto_onu(
                    registro, registro.tag
                )
            else:
                candidato = transformar_sujeto_ofac(registro)

            if validar_sujeto(candidato):
                continue

            if clave not in claves_validas:
                continue

            if clave in procesados:
                continue

            procesados.add(clave)

            relacionados = {
                "alias": transformar_alias(registro, fuente),
                "direcciones": transformar_direcciones(
                    registro, fuente
                ),
                "nacionalidades": transformar_nacionalidades(
                    registro, fuente
                ),
                "fechas_nacimiento":
                    transformar_fechas_nacimiento(
                        registro, fuente
                    ),
                "programas": transformar_programas(
                    registro, fuente
                )
            }

            for tabla, elementos in relacionados.items():

                vistos = set()

                for datos in elementos:

                    firma = tuple(datos.items())

                    if not validar_relacionados(datos, tabla):
                        motivo = "Elemento vacío o inválido"

                    elif firma in vistos:
                        motivo = "Elemento duplicado"

                    else:
                        motivo = None

                    if motivo:

                        rechazados.append({
                            "fuente": fuente,
                            "id_origen": id_origen,
                            "tabla": tabla,
                            "motivo": motivo
                        })

                        continue

                    vistos.add(firma)

                    datos["fuente"] = fuente
                    datos["id_sujeto_origen"] = id_origen

                    resultados[tabla].append(datos)

    return resultados, rechazados