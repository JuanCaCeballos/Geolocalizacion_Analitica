"""
Este proceso ETL se encarga de limpiar, normalizar e integrar la información
relacionada con los grados académicos de los estudiantes.
Se realiza la integración con el archivo original de geolocalización para
calcular el puntaje promedio de geolocalización por programa y
año de grado.
"""

# Importación de las librerias necesarias
import pandas as pd
import os

# Configuración de rutas
INPUT_FILE = 'DATA/GRADOS.CSV'
GEO_FILE = 'DATA/GEOLOCALIZACION_ESTUDIANTES.csv'
OUTPUT_FOLDER = 'DATA_NORMALIZADA'
OUTPUT_FILE = 'grados_promedio.xlsx'


def main():

# Carga de datos utilizando pandas, se da tratamiento a encoding

    grados = pd.read_csv(
        INPUT_FILE,
        sep=';',
        encoding='latin-1'
    )

# Validación de cantidad de registros cargados 
    print(f"Registros de grados cargados: {grados.shape[0]}")

# Selección de columnas, las que no estan especificadas las considero fuera del alcance
    columnas = [
        'tipo_doc_unico',
        'NUMERO',
        'grad_annio',
        'grad_semestre',
        'NIVEL',
        'TITULACION',
        'ESCUELA',
        'SEDE_GRADO',
        'PROGRAMA_PROFESIONAL',
        'NOM_PROGRAMA_PROFESIONAL',
        'METODOLOGIA',
        'SCORE_M0'
    ]

    grados = grados[columnas]

# Conversión de tipos de dato  
    grados['grad_annio'] = pd.to_numeric(grados['grad_annio'], errors='coerce')
    grados['grad_semestre'] = pd.to_numeric(grados['grad_semestre'], errors='coerce')
    grados['SCORE_M0'] = pd.to_numeric(grados['SCORE_M0'], errors='coerce')


# Limpieza de datos
    grados = grados.dropna(subset=['NUMERO', 'grad_annio'])

    grados['NUMERO'] = (
        grados['NUMERO']
        .astype(str)
        .str.replace('.0', '', regex=False)
        .str.strip()
    )

# Normalización de texto
    columnas_texto = [
        'tipo_doc_unico',
        'NIVEL',
        'TITULACION',
        'ESCUELA',
        'SEDE_GRADO',
        'PROGRAMA_PROFESIONAL',
        'NOM_PROGRAMA_PROFESIONAL',
        'METODOLOGIA'
    ]

    for col in columnas_texto:
        grados[col] = grados[col].astype(str).str.upper().str.strip()

    
# Carga y preparación del CSV GEOLOCALIZACION ESTUDIANTES
        geo = pd.read_csv(
        GEO_FILE,
        sep=';',
        encoding='latin-1'
    )

    geo = geo[['Identificacion', 'score']]

    geo['Identificacion'] = (
        geo['Identificacion']
        .astype(str)
        .str.replace('.0', '', regex=False)
        .str.strip()
    )

    geo['score'] = pd.to_numeric(geo['score'], errors='coerce')

    geo = geo.dropna(subset=['Identificacion', 'score'])

    print(f"Registros de geolocalización cargados: {geo.shape[0]}")

    
#Calculo del score promedio por estudiante   
    geo_score_estudiante = (
        geo
        .groupby('Identificacion')
        .agg(score_promedio=('score', 'mean'))
        .reset_index()
    )

    geo_score_estudiante['score_promedio'] = geo_score_estudiante['score_promedio'].round(2)

# Integración GRADOS y GEOLOCALIZACION_ESTUDIANTES
    grados_geo = grados.merge(
        geo_score_estudiante,
        left_on='NUMERO',
        right_on='Identificacion',
        how='left'
    )
    grados_resumen = (
        grados_geo
        .groupby(['NOM_PROGRAMA_PROFESIONAL', 'grad_annio'])
        .agg(
            score_promedio_geo=('score_promedio', 'mean'),
            total_estudiantes=('NUMERO', 'count')
        )
        .reset_index()
    )

    grados_resumen['score_promedio_geo'] = grados_resumen['score_promedio_geo'].round(2)

#Exportar Excel y confirmación
    output_path = os.path.join(OUTPUT_FOLDER, OUTPUT_FILE)
    grados_resumen.to_excel(output_path, index=False)

    print(f"Archivo generado correctamente: {output_path}")
    print(grados_resumen.head())


if __name__ == "__main__":
    main()
