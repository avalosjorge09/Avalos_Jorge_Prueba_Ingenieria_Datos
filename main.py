from collections import Counter
from src.extraccion import extraer_onu, extraer_ofac
from src.transformacion import (
    transformar_sujetos,
    transformar_relacionados
)
from src.carga import cargar_datos

def main():
    try:

        print("Inicio proceso ETL\n")

        individuos, entidades = extraer_onu()

        print("extracion ONU exitosa")
        print("Individuos: ", len(individuos))
        print("Entidades: ", len(entidades))

        registros = extraer_ofac()

        print("\nExtracion OFAC exitosa")
        print("Registros OFAC: ", len(registros))

        total = (len(individuos) + len(entidades) + len(registros))

        print("\n Total extraccion: ", total)

        #Iniciar transformacion
        print("\nIniciando transformacion")

        sujetos, rechazados = transformar_sujetos(
            individuos,
            entidades, 
            registros
        )

        print("Sujetos validos: ", len(sujetos))
        print("Sujetos rechazados: ", len(rechazados))

        if total != len(sujetos) + len(rechazados):
            raise ValueError("Error de conciliacion")

        print("Conciliacion exitosa")

        # Transformar elementos relacionados
        relacionados, rechazos_relacionados = (
            transformar_relacionados(
                individuos,
                entidades,
                registros,
                sujetos
            )
        )

        print("\n--- RESULTADOS DE TRANSFORMACION ---")

        print("Sujetos:", len(sujetos))

        for tabla, datos in relacionados.items():

            print(tabla, ":", len(datos))

        print("Sujetos rechazados:", len(rechazados))

        print(
            "Elementos relacionados rechazados:",
            len(rechazos_relacionados)
        )

        print("\n--- Rechazados ---")

        motivos = Counter(
            (registros["fuente"], registros["tabla"], registros["motivo"])
            for registros in rechazos_relacionados
        )

        for (fuente, tabla, motivo), cantidad in motivos.items():
            print(f"{fuente} | {tabla} | {motivo}: {cantidad}")

        print("\nIniicar carga de datos en postgreSQL")
        
        cargar_datos(
            sujetos,
            relacionados
        )

        print("Proceso ETL finalizado con exito :)")


    except Exception as error:

        print("Error en el proceso: ", error)
        raise

if __name__ == "__main__":
    main()