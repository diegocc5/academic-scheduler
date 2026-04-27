import csv
import re
import logging
from typing import Dict, List, Tuple
from models import Group, Student

# Configure base logger
logging.basicConfig(level=logging.INFO, format='%(levelname)s: %(message)s')

def parse_time(time_str: str) -> float:
    """Parses a robust 'HH:MM' string to decimal hours (e.g. 14.5)."""
    try:
        h, m = map(int, time_str.split(':'))
        return h + m / 60.0
    except ValueError:
        return 0.0

def parse_schedule(schedule_str: str) -> List[Tuple[str, float, float]]:
    """Extracts scheduling tuples (Day, Start, End) from raw Galician UVigo layout."""
    if not schedule_str or schedule_str == "-" or schedule_str.strip() == "":
        return []
    
    parts = schedule_str.split(',')
    parsed = []
    days_map = {"luns": "Lunes", "martes": "Martes", "mércores": "Miercoles", "xoves": "Jueves", "venres": "Viernes"}
    
    for part in parts:
        match = re.search(r'([a-zA-ZáéíóúÁÉÍÓÚñÑ]+)[\s]+(\d{1,2}:\d{2})-(\d{1,2}:\d{2})', part)
        if match:
            dia_gal = match.group(1).lower()
            start_str = match.group(2)
            end_str = match.group(3)
            dia_esp = days_map.get(dia_gal, match.group(1))
            parsed.append((dia_esp, parse_time(start_str), parse_time(end_str)))
            
    return parsed

def load_groups_uvigo(filename: str) -> Dict[str, Group]:
    """Parses the raw university schedule CSV into the Group dictionary database."""
    groups_db: Dict[str, Group] = {}
    try:
        with open(filename, mode='r', encoding='utf-8-sig') as file:
            reader = csv.reader(file)
            for row_idx, row in enumerate(reader, start=1):
                if len(row) < 10 or row[2] == "Curso" or row[2] == "":
                    continue
                
                try:
                    curso = int(row[2])
                    cuatrimestre = int(row[4])
                except ValueError:
                    logging.debug(f"Row {row_idx}: Skipped due to invalid curso/cuatrimestre values.")
                    continue
                    
                sede = row[3]
                g_practicas = row[6]
                asignatura = row[7]
                h_teoria_str = row[8]
                h_practicas_str = row[9]
                
                if h_practicas_str == "-":
                    continue 
                    
                group_id = g_practicas 
                schedule_practicas = parse_schedule(h_practicas_str)
                schedule_teoria = parse_schedule(h_teoria_str)
                capacity = 35  # Enforced upper limit of practical group density limit
                
                unique_key = f"{asignatura}_{group_id}_{sede}"
                
                if unique_key in groups_db:
                    groups_db[unique_key].schedule.extend(schedule_practicas)
                    groups_db[unique_key].theory_schedule.extend(schedule_teoria)
                else:
                    groups_db[unique_key] = Group(
                        group_id=group_id, 
                        course_id=asignatura, 
                        schedule=schedule_practicas, 
                        theory_schedule=schedule_teoria, 
                        capacity=capacity, 
                        location=sede, 
                        curso=curso, 
                        cuatrimestre=cuatrimestre
                    )
        logging.info(f"Loaded {len(groups_db)} practical groups into the database.")
    except FileNotFoundError as e:
        logging.error(f"Cannot find subjects dataset at {filename}.")
        raise e
                
    return groups_db

def load_students_from_csv(filename: str) -> List[Student]:
    """Loads student enrollments from CSV, grouping courses by identity."""
    students_dict: Dict[str, Student] = {}
    try:
        with open(filename, mode='r', encoding='utf-8-sig') as file:
            reader = csv.DictReader(file)
            for row in reader:
                student_id = row['student_id']
                course_id = row['course_id']
                sede_preferida = row['sede_preferida'].strip() 
                
                if student_id not in students_dict:
                    students_dict[student_id] = Student(
                        student_id=student_id, 
                        enrolled_courses=[], 
                        preferences={}
                    )
                
                student = students_dict[student_id]
                student.enrolled_courses.append(course_id)
                student.preferences[course_id] = sede_preferida
                
        logging.info(f"Loaded {len(students_dict)} distinct students from requests file.")
    except FileNotFoundError as e:
        logging.error(f"Cannot find students dataset at {filename}.")
        raise e
            
    return list(students_dict.values())
