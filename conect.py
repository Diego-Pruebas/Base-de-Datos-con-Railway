import mysql.connector

from mysql.connector import Error



def migrate_data():

  """Migra datos de la base de datos local (XAMPP) a la de Railway."""

  

  # ------------------ Conexión a la base de datos de XAMPP (Local) ------------------

  try:

    local_db = mysql.connector.connect(

      host='localhost',

      user='root',

      password='',

      database='Cine' # Nombre de tu base de datos local

    )

    if not local_db.is_connected():

      print("Error: No se pudo conectar a la base de datos local.")

      return

    print("Conexión exitosa a la base de datos local.")

    

  except Error as e:

    print(f"Error al conectar a la base de datos local: {e}")

    return



  # ------------------ Conexión a la base de datos de Railway ------------------

  try:

    railway_db = mysql.connector.connect(

      host='yamabiko.proxy.rlwy.net',

      user='root',

      password='EFuQRXFTBjyAhzQXUdgedhBQWutYOAzS',

      database='railway',

      port=45908

    )

    if not railway_db.is_connected():

      print("Error: No se pudo conectar a la base de datos de Railway.")

      local_db.close()

      return

    print("Conexión exitosa a la base de datos de Railway.")

    

  except Error as e:

    print(f"Error al conectar a la base de datos de Railway: {e}")

    local_db.close()

    return



  # ------------------ Insertar datos de ejemplo en la BD local ------------------

  try:

    local_cursor = local_db.cursor()



    # Limpiar tablas locales antes de insertar para evitar duplicados

    print("Limpiando tablas locales antes de insertar datos de ejemplo...")

    local_cursor.execute("DELETE FROM peliculas")

    local_cursor.execute("DELETE FROM genero")

    local_db.commit()



    # Datos de ejemplo para la tabla 'genero'

    genero_data_to_insert = [

      (1, 'Acción'),

      (2, 'Ciencia Ficción'),

      (3, 'Comedia'),

      (4, 'Drama')

    ]

    sql_insert_genero_local = "INSERT INTO genero (id_genero, nom_genero) VALUES (%s, %s)"

    local_cursor.executemany(sql_insert_genero_local, genero_data_to_insert)

    

    # Datos de ejemplo para la tabla 'peliculas'

    peliculas_data_to_insert = [

      (101, 'Inception', 2.3, 'N', 'Una película sobre los sueños', 2),

      (102, 'The Matrix', 2.1, 'S', 'Un hacker descubre la realidad virtual', 2),

      (103, 'Die Hard', 2.0, 'S', 'Un policía lucha contra terroristas', 1)

    ]

    sql_insert_peliculas_local = "INSERT INTO peliculas (id_pelicula, nom_pelicula, dura_pelicula, doblado, comentario_pelicula, genero_id_genero) VALUES (%s, %s, %s, %s, %s, %s)"

    local_cursor.executemany(sql_insert_peliculas_local, peliculas_data_to_insert)

    

    local_db.commit()

    print("Datos de ejemplo insertados exitosamente en la base de datos local.")



  except Error as e:

    print(f"Error durante la inserción de datos locales: {e}")

    local_db.rollback()

    return



  # ------------------ Migración de la tabla 'genero' a Railway ------------------

  try:

    railway_cursor = railway_db.cursor()



    print("Limpiando la tabla 'genero' en Railway...")

    railway_cursor.execute("DELETE FROM genero")

    railway_db.commit()



    local_cursor.execute("SELECT id_genero, nom_genero FROM genero")

    genero_data_to_migrate = local_cursor.fetchall()

    

    sql_insert_genero_railway = "INSERT INTO genero (id_genero, nom_genero) VALUES (%s, %s)"

    railway_cursor.executemany(sql_insert_genero_railway, genero_data_to_migrate)

    railway_db.commit()

    print(f"Migrados {railway_cursor.rowcount} registros a la tabla 'genero' de Railway.")



  except Error as e:

    print(f"Error durante la migración de 'genero': {e}")

    railway_db.rollback()



  # ------------------ Migración de la tabla 'peliculas' a Railway ------------------

  try:

    print("Limpiando la tabla 'peliculas' en Railway...")

    railway_cursor.execute("DELETE FROM peliculas")

    railway_db.commit()



    local_cursor.execute("SELECT id_pelicula, nom_pelicula, dura_pelicula, doblado, comentario_pelicula, genero_id_genero FROM peliculas")

    peliculas_data_to_migrate = local_cursor.fetchall()



    sql_insert_peliculas_railway = "INSERT INTO peliculas (id_pelicula, nom_pelicula, dura_pelicula, doblado, comentario_pelicula, genero_id_genero) VALUES (%s, %s, %s, %s, %s, %s)"

    railway_cursor.executemany(sql_insert_peliculas_railway, peliculas_data_to_migrate)

    railway_db.commit()

    print(f"Migrados {railway_cursor.rowcount} registros a la tabla 'peliculas' de Railway.")



  except Error as e:

    print(f"Error durante la migración de 'peliculas': {e}")

    railway_db.rollback()



  finally:

    if local_db and local_db.is_connected():

      local_cursor.close()

      local_db.close()

      print("🔒 Conexión local cerrada.")

    if railway_db and railway_db.is_connected():

      railway_cursor.close()

      railway_db.close()

      print("🔒 Conexión de Railway cerrada.")



if __name__ == "__main__":

  migrate_data()