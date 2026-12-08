import logging

from collections import Counter
from src.extraccion import extraer_onu, extraer_ofac
from src.transformacion import (
    transformar_sujetos,
    transformar_relacionados
)
from src.carga import cargar_datos
from src.control import (
    configurar_logging,
    guardar_rechazados
)

def main():

    configurar_logging()

    try:

        logging.info("Inicio proceso ETL\n")

        # Extraccion
        individuos, entidades, archivo_onu = extraer_onu()

        logging.info("Extracion ONU exitosa")
        logging.info("Individuos: %s", len(individuos))
        logging.info("Entidades: %s", len(entidades))

        registros, archivo_ofac = extraer_ofac()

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
        # Carga
        logging.info("\nIniicar carga de datos en postgreSQL")
        
        cargar_datos(
            sujetos,
            relacionados
        )

        logging.info("Proceso ETL finalizado con exito :)")


    except Exception as error:

        logging.exception("Error en el proceso: %s", error)
        raise

if __name__ == "__main__":
    main()