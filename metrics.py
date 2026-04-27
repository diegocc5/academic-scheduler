import logging
from typing import List
from models import Student

def evaluate_quality(students: List[Student]):
    """
    Evaluates the assignments and logs the efficacy metrics via the logging module.
    """
    logging.info("--- MÉTRICAS DE EFICACIA Y CALIDAD ---")
    total_requested = 0
    total_assigned = 0
    pref_met = 0
    teoria_overlaps = 0
    
    for s in students:
        total_requested += len(s.enrolled_courses)
        total_assigned += len(s.assigned_groups)
        for g in s.assigned_groups:
            pref = s.preferences.get(g.course_id, "")
            if pref and pref.lower() in g.location.lower():
                pref_met += 1
            teoria_overlaps += g.check_theory_overlap()
            
    assign_rate = (total_assigned/total_requested)*100 if total_requested else 0
    pref_rate = (pref_met/total_assigned)*100 if total_assigned else 0
    
    logging.info(f"✔️ Tasa de Asignación: {total_assigned} de {total_requested} posibles ({assign_rate:.2f}%)")
    logging.info(f"📍 Preferencia de Sede cumplida: {pref_met} veces ({pref_rate:.2f}%)")
    logging.info(f"⚠️ Minutos totales de solapamiento Teoría-Prácticas: {teoria_overlaps} min")
