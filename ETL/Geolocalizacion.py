
"""Este proceso ETL se encarga de normalizar información de geolocalización
   llevando a cabo la carga de datos crudos desde la carpeta DATA, posteriormente
   se realiza la limpieza y normalización de los datos luego se agrupan los registros 
   por pais y ciudad y por ultimo se exportan los datos limpios para el analisis
   a la carpeta DATA_NORMALIZADA"""

#Importación de las librerias necesarias
import pandas as pd
import os

#Configuración de las rutas relativas
INPUT_FILE = 'DATA\GEOLOCALIZACION_ESTUDIANTES.csv'
OUTPUT_FOLDER = 'DATA_NORMALIZADA'
OUTPUT_FILE = 'geolocalizacion_promedio.xlsx'

def main ():

# Carga de datos utilizando pandas, se da tratamiento a encoding y decimales
    geo = pd.read_csv(
        INPUT_FILE,
        sep = ';',
        encoding = 'latin-1', 
        engine = 'python',
        on_bad_lines = 'skip',
        decimal = ','
        )    

# Validación de cantidad de registros cargados 
    print(f"Registros cargados: {geo.shape[0]}")

# Selección de columnas
    geo = geo [['lat', 
                'lon',
                'score', 
                'ciudad', 
                'pais']]

#Conversión de datos    
    geo['lat'] = pd.to_numeric(geo['lat'], errors='coerce')
    geo['lon'] = pd.to_numeric(geo['lon'], errors='coerce')
    geo['score'] = pd.to_numeric(geo['score'], errors='coerce')

#Limpieza de datos
    geo = geo.dropna(subset=['lat', 'lon', 'score'])

#Normalización de texto
    geo['ciudad'] = geo['ciudad'].str.upper().str.strip()    
    geo['pais'] = geo['pais'].str.upper().str.strip()    

#Agrupamiento
    geo_resumen = (
        geo
        .groupby(['pais', 'ciudad'])
        .agg({
            'score': ['mean', 'count'],
            'lat':'mean',
            'lon':'mean'
        })
        .reset_index()
    )

    geo_resumen.columns = ['pais', 'ciudad', 'score_promedio', 'total_registros', 'latitud', 'longitud']
    geo_resumen['score_promedio'] = geo_resumen['score_promedio'].round(2)
    geo_resumen['latitud'] = geo_resumen['latitud'].round(6)
    geo_resumen['longitud'] = geo_resumen['longitud'].round(6)

#Exportar Excel y confirmación
    output_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILE)
    geo_resumen.to_excel(output_path, index=False)    

    print(f"Archivo generado correctamente: {output_path}")


if __name__ == "__main__":
    main()    

