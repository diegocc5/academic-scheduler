import logging
from typing import List, Dict
from models import Student, Group

def assign_fairly(students: List[Student], groups_db: Dict[str, Group]):
    """
    Executes a Fair Round-Robin & Constrained-First Assignment constraint algorithm.
    """
    logging.info("Starting fair round-robin assignment algorithm...")
    
    # 1. Scarcity Sorting (Constrained-First)
    course_availability = {}
    for group in groups_db.values():
        course_availability[group.course_id] = course_availability.get(group.course_id, 0) + 1
        
    for student in students:
        student.enrolled_courses.sort(key=lambda c: course_availability.get(c, 0))
        
    # 2. Round-Robin Assignment
    if not students: 
        return
        
    max_courses = max(len(s.enrolled_courses) for s in students)
    
    for round_index in range(max_courses):
        for student in students:
            if round_index >= len(student.enrolled_courses):
                continue 
                
            course_id = student.enrolled_courses[round_index]
            
            best_group = None
            best_score = -float('inf')

            available_groups = [g for g in groups_db.values() if g.course_id == course_id and g.has_capacity()]

            for group in available_groups:
                invalid = False
                for assigned_group in student.assigned_groups:
                    if group.check_overlap(assigned_group):
                        invalid = True
                        break
                    # Mismo año académico (curso) requiere sede idéntica
                    if group.curso == assigned_group.curso and group.location != assigned_group.location:
                        invalid = True
                        break
                
                if invalid:
                    continue 
                
                # Alumnos de 4º curso: DEBEN ir a Campus
                if group.curso == 4 and "Campus" not in group.location:
                   continue 
                
                score = student.get_preference_score(course_id, group)
                
                if score > best_score:
                    best_score = score
                    best_group = group

            if best_group:
                student.assigned_groups.append(best_group)
                best_group.enrolled_students.append(student.student_id)
            else:
                logging.debug(f"Failed to assign {student.student_id} to {course_id} in Round {round_index+1}")

    logging.info("Schedule assignment engine complete.")
