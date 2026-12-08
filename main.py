import logging

from collections import Counter
from src.extraccion import extraer_onu, extraer_ofac
from src.transformacion import (
    transformar_sujetos,
    transformar_relacionados
)
from src.carga import cargar_datos, conectar_bd

from src.control import (
    configurar_logging,
    guardar_rechazados,
    iniciar_bitacora, 
    finalizar_bitacora
)

from src.notificacion import enviar_correo

def main():

    configurar_logging()

    conexion_control = None
    ejecuciones = {}

    archivos = {
        "ONU": None,
        "OFAC": None
    }

    entradas = {
        "ONU": 0,
        "OFAC": 0
    }

    cargados = Counter()
    descartados = Counter()
    duplicados = Counter()

    try:

        logging.info("Inicio proceso ETL\n")

        conexion_control = conectar_bd()

        for fuente in ["ONU", "OFAC"]:
            ejecuciones[fuente] = iniciar_bitacora(
                conexion_control,
                fuente
            )

        # Extraccion ONU
        individuos, entidades, archivo_onu = extraer_onu()

        entradas["ONU"] = len(individuos) + len(entidades)
        archivos["ONU"] = str(archivo_onu)

        logging.info("Extracion ONU exitosa")
        logging.info("Individuos: %s", len(individuos))
        logging.info("Entidades: %s", len(entidades))

        # Extraccion ONU
        registros, archivo_ofac = extraer_ofac()

        entradas["OFAC"] = len(registros)
        archivos["OFAC"] = str(archivo_ofac)

        logging.info("\nExtracion OFAC exitosa")
        logging.info("Registros OFAC: %s", len(registros))

        total = (len(individuos) + len(entidades) + len(registros))

        logging.info("\n Total extraccion: %s", total)

        #Transformacion
        logging.info("\nIniciando transformacion")

        sujetos, rechazados = transformar_sujetos(
            individuos,
            entidades, 
            registros
        )

        logging.info("Sujetos validos: %s", len(sujetos))
        logging.info("Sujetos rechazados: %s", len(rechazados))

        if total != len(sujetos) + len(rechazados):
            raise ValueError("Error de conciliacion")

        logging.info("Conciliacion exitosa")

        # Transformar elementos relacionados
        relacionados, rechazos_relacionados = (
            transformar_relacionados(
                individuos,
                entidades,
                registros,
                sujetos
            )
        )

        logging.info("\n--- RESULTADOS DE TRANSFORMACION ---")

        logging.info("Sujetos: %s", len(sujetos))

        for tabla, datos in relacionados.items():

            print(tabla, ":", len(datos))

        logging.info("Sujetos rechazados: %s", len(rechazados))

        logging.warning(
            "Elementos relacionados rechazados: %s",
            len(rechazos_relacionados)
        )

        logging.info("\n--- Rechazados ---")

        motivos = Counter(
            (registros["fuente"], registros["tabla"], registros["motivo"])
            for registros in rechazos_relacionados
        )

        for (fuente, tabla, motivo), cantidad in motivos.items():
            print(f"{fuente} | {tabla} | {motivo}: {cantidad}")

        guardar_rechazados(rechazados,"sujetos_rechazados")
        guardar_rechazados(rechazos_relacionados,"elementos_rechazados")

        for registro in rechazados:

            fuente = registro["fuente"]

            if "DUPLICADO" in registro["motivo"].upper():
                duplicados[fuente] += 1

        else:
            descartados[fuente] += 1

        # Carga
        logging.info("\nIniicar carga de datos en postgreSQL")
        
        cargar_datos(
            sujetos,
            relacionados
        )

        cargados = Counter(
            sujeto["fuente"]
            for sujeto in sujetos
        )

        for fuente, id_ejecucion in ejecuciones.items():

            finalizar_bitacora(
                conexion_control,
                id_ejecucion,
                "EXITOSO",
                archivos[fuente],
                entradas[fuente],
                cargados[fuente],
                descartados[fuente],
                duplicados[fuente],
                "Carga finalizada correctamente"
            )

        logging.info("Proceso ETL finalizado con exito :)")


    except Exception as error:

        logging.exception("Error en el proceso ETL: %s", error)
        enviar_correo()

        if conexion_control is not None:

            conexion_control.rollback()

            for fuente, id_ejecucion in ejecuciones.items():

                try:

                    finalizar_bitacora(
                        conexion_control,
                        id_ejecucion,
                        "ERROR",
                        archivos[fuente],
                        entradas[fuente],
                        cargados[fuente],
                        descartados[fuente],
                        duplicados[fuente],
                        str(error)
                    )

                except Exception:

                    conexion_control.rollback()

                    logging.exception(
                        "No se pudo actualizar la bitácora"
                    )

        raise
    
    finally:
        if conexion_control is not None:
            conexion_control.close()

if __name__ == "__main__":
    main()