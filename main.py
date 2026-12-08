from src.extraccion import extraer_onu, extraer_ofac
from src.transformacion import transformar_sujetos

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

    except Exception as error:

        print("Error en el proceso: ", error)
        raise

if __name__ == "__main__":
    main()