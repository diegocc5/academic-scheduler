import csv
import logging
from parser import load_groups_uvigo

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def dump_parsed_schedules(filename: str = "horarios_parseados.csv", source_file: str = r"C:\uvigoauto.csv"):
    groups_db = load_groups_uvigo(source_file)
    logging.info(f"Exporting schedules to {filename}...")
    
    with open(filename, mode='w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["Asignatura", "Grupo", "Sede", "Curso", "Cuatrimestre", "Tipo_Clase", "Dia", "Hora_Inicio", "Hora_Fin"])
        
        # Iterar sobre la base de datos de grupos y extraer cada bloque horario detectado
        for key, group in groups_db.items():
            
            # 1. Volcar Horarios de Teoría
            for day, start, end in group.theory_schedule:
                # Convertimos las horas decimales de vuelta a formato HH:MM legibles
                start_str = f"{int(start):02d}:{int((start % 1) * 60):02d}"
                end_str = f"{int(end):02d}:{int((end % 1) * 60):02d}"
                writer.writerow([group.course_id, "TEORIA_COMUN", group.location, group.curso, group.cuatrimestre, "Teoría", day, start_str, end_str])
                
            # 2. Volcar Horarios de Prácticas
            for day, start, end in group.schedule:
                start_str = f"{int(start):02d}:{int((start % 1) * 60):02d}"
                end_str = f"{int(end):02d}:{int((end % 1) * 60):02d}"
                writer.writerow([group.course_id, group.group_id, group.location, group.curso, group.cuatrimestre, "Prácticas", day, start_str, end_str])

if __name__ == "__main__":
    dump_parsed_schedules()
    logging.info("¡Horarios volcados a horarios_parseados.csv exitosamente!")
