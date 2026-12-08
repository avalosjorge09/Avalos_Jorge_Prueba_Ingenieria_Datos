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

            print("Conexion exitosa")
            print("DB: ", resultado[0])
            print("Usuario: ", resultado[1])


                        
