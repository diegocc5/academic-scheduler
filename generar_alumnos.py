import csv
import random
import logging
from typing import Dict, Any

logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def get_courses_info(filename: str) -> Dict[str, Dict[str, Any]]:
    # Retorna un dict: {course_id: {'curso': X, 'cuatrimestre': Y, 'especialidad': Z}}
    courses = {}
    with open(filename, mode='r', encoding='utf-8-sig') as file:
        reader = csv.reader(file)
        for row in reader:
            if len(row) < 10 or row[2] == "Curso" or row[2] == "":
                continue
            
            curso = int(row[2])
            cuatrimestre = int(row[4])
            g_teoria = row[5] # Ej: AE1, AA1, A01
            asignatura = row[7]
            h_practicas = row[9]
            
            # Determinamos especialidad en 4º basada en el grupo de teoría (AE1 = Electronica, AA1 = Automatica)
            especialidad = None
            if curso == 4:
                if g_teoria.startswith('AE'):
                    especialidad = 'Electronica'
                elif g_teoria.startswith('AA'):
                    especialidad = 'Automatica'
                    
            if h_practicas != "-":
                if asignatura not in courses:
                    courses[asignatura] = {
                        'curso': curso,
                        'cuatrimestre': cuatrimestre,
                        'especialidad': especialidad
                    }
    return courses

def generate_students(courses_info: Dict[str, Dict[str, Any]], output_file: str, num_students: int = 50):
    sedes = ["Campus", "Cidade"]
    course_names = list(courses_info.keys())
    
    with open(output_file, mode='w', encoding='utf-8-sig', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(["student_id", "course_id", "sede_preferida"])
        
        for i in range(1, num_students + 1):
            student_id = f"Alumno_{i:03d}"
            
            num_courses = random.randint(7, 10)
            target_c1 = num_courses // 2
            target_c2 = num_courses - target_c1
            
            student_specialty = random.choice(['Electronica', 'Automatica'])
            
            sedes_por_curso = {
                1: random.choice(sedes),
                2: random.choice(sedes),
                3: random.choice(sedes),
                4: "Campus"
            }
            
            # EL ALUMNO AHORA TIENE UN CURSO BASE (2º o 3º)
            # Excluimos 1º curso para la prueba solicitada.
            # Solo matricula asignaturas de su curso base o del curso superior (+1)
            # Nunca puede mezclar 2º con 4º, o 2º, 3º y 4º a la vez.
            curso_base = random.randint(2, 3) 
            cursos_permitidos = [curso_base, curso_base + 1]
            
            chosen_courses = []
            c1_count = 0
            c2_count = 0
            
            shuffled_courses = course_names.copy()
            random.shuffle(shuffled_courses)
            
            for course in shuffled_courses:
                info = courses_info[course]
                
                # RESTRICCIÓN DE LÓGICA ACADÉMICA (solo cursos permitidos)
                if info['curso'] not in cursos_permitidos:
                    continue
                
                if info['curso'] == 4 and info['especialidad'] and info['especialidad'] != student_specialty:
                    continue 
                    
                if info['cuatrimestre'] == 1 and c1_count < target_c1:
                    chosen_courses.append(course)
                    c1_count += 1
                elif info['cuatrimestre'] == 2 and c2_count < target_c2:
                    chosen_courses.append(course)
                    c2_count += 1
                    
                if len(chosen_courses) == num_courses:
                    break
            
            # Escribir con la sede individual por asignatura (heredada de su año/curso)
            for course in chosen_courses:
                info = courses_info[course]
                sede_pref = sedes_por_curso[info['curso']]
                writer.writerow([student_id, course, sede_pref])

if __name__ == "__main__":
    uvigo_file = r"C:\uvigoauto.csv"
    output_file = "alumnos_masivos.csv"
    
    courses_info = get_courses_info(uvigo_file)
    logging.info(f"Encontradas {len(courses_info)} asignaturas con prácticas.")
    
    generate_students(courses_info, output_file, 500)
    logging.info(f"Generado {output_file} con 500 alumnos matriculados entre 7 y 10 asignaturas. Sede elegida por asignatura (4º curso fijado a Campus). Filtrado realista por cursos consecutivos.")
