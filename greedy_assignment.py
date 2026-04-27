import argparse
import logging
import os
from parser import load_groups_uvigo, load_students_from_csv
from scheduler import assign_fairly
from metrics import evaluate_quality
from render_html import render_html_calendars

def setup_logging():
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s [%(levelname)s] %(message)s',
        datefmt='%H:%M:%S'
    )

def main():
    setup_logging()
    
    parser = argparse.ArgumentParser(description="Orquestador de Asignación de Horarios Académicos")
    parser.add_argument('--groups', type=str, default=r"C:\uvigoauto.csv", help="Ruta al CSV de grupos de UVigo")
    parser.add_argument('--students', type=str, default="alumnos_masivos.csv", help="Ruta al CSV de solicitudes de alumnos")
    parser.add_argument('--output', type=str, default="calendarios_alumnos.html", help="Ruta de salida para el reporte HTML")
    
    args = parser.parse_args()
    
    # 1. Carga de Datos
    logging.info("--- PASO 1: CARGA DE DATOS ---")
    groups_db = load_groups_uvigo(args.groups)
    students_list = load_students_from_csv(args.students)
    
    if not groups_db or not students_list:
        logging.error("No se pudieron cargar los datasets requeridos. Abortando.")
        return
        
    # 2. Planificación
    logging.info("\n--- PASO 2: ASIGNACIÓN DE HORARIOS (Algoritmo Justo) ---")
    assign_fairly(students_list, groups_db)
    
    # 3. Evaluación
    logging.info("\n--- PASO 3: ANÁLISIS DE CALIDAD ---")
    evaluate_quality(students_list)
    
    # 4. Generación de Web Visual
    logging.info("\n--- PASO 4: GENERACIÓN DE REPORTE (HTML) ---")
    html_path = render_html_calendars(students_list, filename=args.output)
    
    logging.info(f"\n✅ Proceso completado con éxito. Resultados interactivos guardados en: {os.path.abspath(html_path)}")

if __name__ == "__main__":
    main()
