import psycopg

def conectar_bd():
    conexion = psycopg.connect(
        dbname ="onu_ofac_db"
    )

    return conexion

if __name__ == "__main__":
    with conectar_bd() as conexion:
        with conexion.cursor() as cursor:
            cursor.execute(
                "SELECT current_database(), current_user"
            )

            resultado = cursor.fetchone()

            print("✅ Conexion exitosa")
            # print("DB: ", resultado[0])
            # print("Usuario: ", resultado[1])


def cargar_sujetos(cursor, sujetos):

    consulta = """
        INSERT INTO sujetos (
            fuente,
            id_origen,
            tipo_sujeto,
            primer_nombre,
            segundo_nombre,
            tercer_nombre,
            cuarto_nombre,
            apellido,
            nombre_completo,
            nombre_original,
            tipo_original,
            referencia,
            fecha_inclusion,
            comentarios
        )
        VALUES (
            %(fuente)s,
            %(id_origen)s,
            %(tipo_sujeto)s,
            %(primer_nombre)s,
            %(segundo_nombre)s,
            %(tercer_nombre)s,
            %(cuarto_nombre)s,
            %(apellido)s,
            %(nombre_completo)s,
            %(nombre_original)s,
            %(tipo_original)s,
            %(referencia)s,
            %(fecha_inclusion)s,
            %(comentarios)s
        )
        ON CONFLICT (fuente, id_origen)
        DO UPDATE SET
            tipo_sujeto = EXCLUDED.tipo_sujeto,
            primer_nombre = EXCLUDED.primer_nombre,
            segundo_nombre = EXCLUDED.segundo_nombre,
            tercer_nombre = EXCLUDED.tercer_nombre,
            cuarto_nombre = EXCLUDED.cuarto_nombre,
            apellido = EXCLUDED.apellido,
            nombre_completo = EXCLUDED.nombre_completo,
            nombre_original = EXCLUDED.nombre_original,
            tipo_original = EXCLUDED.tipo_original,
            referencia = EXCLUDED.referencia,
            fecha_inclusion = EXCLUDED.fecha_inclusion,
            comentarios = EXCLUDED.comentarios
    """

    cursor.executemany(consulta, sujetos)

    print("Sujetos procesados:", len(sujetos))


def obtener_ids_sujetos(cursor):

    cursor.execute("""
        SELECT id, fuente, id_origen
        FROM sujetos
    """)

    identificadores = {}

    for id_sujeto, fuente, id_origen in cursor.fetchall():

        identificadores[(fuente, id_origen)] = id_sujeto

    return identificadores
                        
def limpiar_tablas(cursor):

    cursor.execute("""
        TRUNCATE TABLE
            alias,
            direcciones,
            nacionalidades,
            fechas_nacimiento,
            programas,
            sujetos
        RESTART IDENTITY
    """)

    print("Tablas limpias para la carga")


def asignar_ids(registros, identificadores):

    resultado = []

    for registro in registros:

        clave = (
            registro["fuente"],
            registro["id_sujeto_origen"]
        )

        nuevo_registro = registro.copy()

        nuevo_registro["sujeto_id"] = identificadores[clave]

        resultado.append(nuevo_registro)

    return resultado

def cargar_alias(cursor, registros):

    consulta = """
        INSERT INTO alias (
            sujeto_id,
            id_origen,
            nombre_alias,
            tipo_alias,
            calidad,
            notas
        )
        VALUES (
            %(sujeto_id)s,
            %(id_origen)s,
            %(nombre_alias)s,
            %(tipo_alias)s,
            %(calidad)s,
            %(notas)s
        )
    """

    cursor.executemany(consulta, registros)

    print("Alias cargados:", len(registros))

def cargar_direcciones(cursor, registros):

    consulta = """
        INSERT INTO direcciones (
            sujeto_id,
            pais,
            ciudad,
            estado_provincia,
            direccion,
            codigo_postal,
            notas
        )
        VALUES (
            %(sujeto_id)s,
            %(pais)s,
            %(ciudad)s,
            %(estado_provincia)s,
            %(direccion)s,
            %(codigo_postal)s,
            %(notas)s
        )
    """

    cursor.executemany(consulta, registros)

    print("Direcciones cargadas:", len(registros))

def cargar_nacionalidades(cursor, registros):

    consulta = """
        INSERT INTO nacionalidades (
            sujeto_id,
            pais,
            tipo_relacion
        )
        VALUES (
            %(sujeto_id)s,
            %(pais)s,
            %(tipo_relacion)s
        )
    """

    cursor.executemany(consulta, registros)

    print("Nacionalidades cargadas:", len(registros))

def cargar_fechas_nacimiento(cursor, registros):

    consulta = """
        INSERT INTO fechas_nacimiento (
            sujeto_id,
            fecha_original,
            fecha_exacta,
            anio,
            desde_anio,
            hasta_anio,
            tipo_fecha,
            notas
        )
        VALUES (
            %(sujeto_id)s,
            %(fecha_original)s,
            %(fecha_exacta)s,
            %(anio)s,
            %(desde_anio)s,
            %(hasta_anio)s,
            %(tipo_fecha)s,
            %(notas)s
        )
    """

    cursor.executemany(consulta, registros)

    print("Fechas de nacimiento cargadas:", len(registros))

def cargar_programas(cursor, registros):

    consulta = """
        INSERT INTO programas (
            sujeto_id,
            programa
        )
        VALUES (
            %(sujeto_id)s,
            %(programa)s
        )
    """

    cursor.executemany(consulta, registros)

    print("Programas cargados:", len(registros))

def validar_carga(cursor, sujetos, relacionados):

    cantidades = {
        "sujetos": len(sujetos),
        "alias": len(relacionados["alias"]),
        "direcciones": len(relacionados["direcciones"]),
        "nacionalidades": len(relacionados["nacionalidades"]),
        "fechas_nacimiento": len(relacionados["fechas_nacimiento"]),
        "programas": len(relacionados["programas"])
    }

    print("\n--- VALIDACION DE CARGA ---")

    for tabla, esperado in cantidades.items():

        cursor.execute(f"SELECT COUNT(*) FROM {tabla}")

        encontrado = cursor.fetchone()[0]

        print(
            f"{tabla}: "
            f"Esperados={esperado} | "
            f"Cargados={encontrado}"
        )

        if esperado != encontrado:

            raise ValueError(
                f"Error de conciliacion en {tabla}"
            )

    print("Conciliacion de carga exitosa")

def cargar_datos(sujetos, relacionados):

    # Evitar reemplazar las tablas si falta una fuente
    fuentes = {sujeto["fuente"] for sujeto in sujetos}

    if fuentes != {"ONU", "OFAC"}:

        raise ValueError("No se recibieron ambas fuentes")

    conexion = conectar_bd()

    try:

        with conexion.cursor() as cursor:

            limpiar_tablas(cursor)

            cargar_sujetos(cursor, sujetos)

            identificadores = obtener_ids_sujetos(cursor)

            cargar_alias(
                cursor,
                asignar_ids(
                    relacionados["alias"],
                    identificadores
                )
            )

            cargar_direcciones(
                cursor,
                asignar_ids(
                    relacionados["direcciones"],
                    identificadores
                )
            )

            cargar_nacionalidades(
                cursor,
                asignar_ids(
                    relacionados["nacionalidades"],
                    identificadores
                )
            )

            cargar_fechas_nacimiento(
                cursor,
                asignar_ids(
                    relacionados["fechas_nacimiento"],
                    identificadores
                )
            )

            cargar_programas(
                cursor,
                asignar_ids(
                    relacionados["programas"],
                    identificadores
                )
            )

            validar_carga(
                cursor,
                sujetos,
                relacionados
            )

        conexion.commit()

        print("\nCarga a PostgreSQL exitosa")

    except Exception as error:

        conexion.rollback()

        print("Error durante la carga:", error)

        raise

    finally:

        conexion.close()