import os
import logging
from typing import List
from models import Student

def render_html_calendars(students: List[Student], filename: str = "calendarios.html") -> str:
    logging.info(f"Generating HTML report at {filename}...")
    
    # 1. Compute statistics
    course_counts = {}
    subject_counts = {}
    group_counts = {}

    for student in students:
        courses_seen = set()
        subjects_seen = set()
        for g in student.assigned_groups:
            if g.curso not in courses_seen:
                course_counts[g.curso] = course_counts.get(g.curso, 0) + 1
                courses_seen.add(g.curso)
            
            if g.course_id not in subjects_seen:
                subject_counts[g.course_id] = subject_counts.get(g.course_id, 0) + 1
                subjects_seen.add(g.course_id)
                
            group_key = f"{g.course_id} - {g.group_id}"
            group_counts[group_key] = group_counts.get(group_key, 0) + 1

    # Formatting stats html
    stats_html = """
    <div class="stats-container">
        <h2>📊 Estadísticas Globales de Alumnos Asignados</h2>
        <div class="stats-grid">
            <div class="stat-card">
                <h3>Por Curso</h3>
                <ul>
"""
    for c in sorted(course_counts.keys()):
        stats_html += f"<li>Curso {c}º: <strong>{course_counts[c]}</strong> alumnos</li>"
    stats_html += """
                </ul>
            </div>
            <div class="stat-card">
                <h3>Por Asignatura</h3>
                <ul>
"""
    for s in sorted(subject_counts.keys()):
        stats_html += f"<li>{s}: <strong>{subject_counts[s]}</strong> alumnos</li>"
    stats_html += """
                </ul>
            </div>
            <div class="stat-card">
                <h3>Por Grupo Práctico</h3>
                <ul>
"""
    for g in sorted(group_counts.keys()):
        stats_html += f"<li>{g}: <strong>{group_counts[g]}</strong> alumnos</li>"
    stats_html += """
                </ul>
            </div>
        </div>
    </div>
"""

    html = f"""<!DOCTYPE html>
<html>
<head>
    <meta charset="utf-8">
    <title>Calendarios Universitarios</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; background-color: #f4f7f6; margin: 0; padding: 20px; color: #333; }}
        h1 {{ text-align: center; color: #2c3e50; margin-bottom: 30px; }}
        
        .stats-container {{ background: white; border-radius: 8px; padding: 20px; margin-bottom: 40px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .stats-container h2 {{ margin-top: 0; color: #34495e; border-bottom: 2px solid #ecf0f1; padding-bottom: 10px; }}
        .stats-grid {{ display: grid; grid-template-columns: repeat(auto-fit, minmax(280px, 1fr)); gap: 20px; margin-top: 15px; }}
        .stat-card {{ background: #f8f9fa; border-radius: 6px; padding: 15px; border-left: 5px solid #3498db; box-shadow: 0 1px 3px rgba(0,0,0,0.05); }}
        .stat-card h3 {{ margin-top: 0; color: #2980b9; margin-bottom: 12px; font-size: 1.1em; }}
        .stat-card ul {{ list-style-type: none; padding-left: 0; margin: 0; }}
        .stat-card li {{ padding: 6px 0; border-bottom: 1px solid #eee; font-size: 0.95em; display: flex; justify-content: space-between; }}
        .stat-card li:last-child {{ border-bottom: none; }}
        
        .student-container {{ background: white; border-radius: 8px; padding: 20px; margin-bottom: 40px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); }}
        .header-panel {{ display: flex; justify-content: space-between; border-bottom: 2px solid #3498db; padding-bottom: 15px; margin-bottom: 20px; }}
        .student-name {{ font-size: 1.8em; font-weight: bold; color: #2980b9; margin-bottom: 10px; }}
        .info-panel {{ font-size: 0.9em; line-height: 1.4; color: #555; max-width: 40%;}}
        .unassigned {{ color: white; background-color: #e74c3c; padding: 5px 10px; border-radius: 4px; font-weight: bold; font-size: 0.9em; display: inline-block;}}
        
        .calendars-wrapper {{ display: flex; gap: 20px; flex-wrap: wrap; }}
        .semester-container {{ flex: 1; min-width: 400px; border: 1px solid #ddd; border-radius: 8px; overflow: hidden; }}
        .semester-title {{ background-color: #2c3e50; color: white; text-align: center; padding: 10px; margin: 0; font-size: 1.2em; }}
        
        table {{ width: 100%; border-collapse: collapse; table-layout: fixed; }}
        th, td {{ border: 1px solid #eee; text-align: center; vertical-align: top; }}
        th {{ background-color: #ecf0f1; font-weight: bold; color: #34495e; padding: 8px; font-size: 0.9em; }}
        .time-col {{ width: 12%; background-color: #f8f9fa; font-weight: bold; color: #7f8c8d; font-size: 0.8em; }}
        
        td {{ position: relative; height: 35px; padding: 0; }} 
        
        .class-block {{
            position: absolute;
            left: 2%;
            width: 96%;
            color: white;
            border-radius: 4px;
            padding: 4px;
            font-size: 0.75em;
            line-height: 1.2;
            box-shadow: 0 1px 3px rgba(0,0,0,0.3);
            overflow: hidden;
            z-index: 10;
            box-sizing: border-box;
            display: flex;
            flex-direction: column;
            justify-content: center;
        }}
        .practica {{ background-color: #3498db; border-left: 4px solid #2980b9; }}
        .teoria {{ background-color: #2ecc71; border-left: 4px solid #27ae60; color: #1a4f2c; }}
        
    </style>
</head>
<body>
    <h1>Resultados de Asignación Académica</h1>
    {stats_html}
"""
    
    dias_idx = {"Lunes": 1, "Martes": 2, "Miercoles": 3, "Jueves": 4, "Viernes": 5}
    horas_mostrar = range(8, 22) 

    for student in students:
        not_assigned = set(student.enrolled_courses) - set([g.course_id for g in student.assigned_groups])
        unassigned_html = f"<div class='unassigned'>❌ Sin hueco: {', '.join(not_assigned)}</div>" if not_assigned else ""
        
        courses_info_html = "<strong>Matrícula:</strong><ul style='margin-top:5px; padding-left:20px;'>"
        for g in student.assigned_groups:
             courses_info_html += f"<li>{g.course_id} (Curso {g.curso}º)</li>"
        courses_info_html += "</ul>"
        
        html += f"""
    <div class="student-container">
        <div class="header-panel">
            <div>
                <div class="student-name">🧑‍🎓 {student.student_id}</div>
                <div><strong>Prioridad de Sede:</strong> {student.preferences[student.enrolled_courses[0]] if student.enrolled_courses else '-'}</div>
                {unassigned_html}
            </div>
            <div class="info-panel">
                {courses_info_html}
            </div>
        </div>
        
        <div class="calendars-wrapper">
"""
        
        blocks_by_cell = {}
        for group in student.assigned_groups:
            # 1. Bloques de TEORÍA
            for d_name, start_h, end_h in group.theory_schedule:
                if d_name not in dias_idx: continue
                q = group.cuatrimestre
                d = dias_idx[d_name]
                h_base = int(start_h)
                
                duracion_minutos = (end_h - start_h) * 60
                min_offset_perc = ((start_h - h_base) * 60 / 60) * 100
                height_perc = (duracion_minutos / 60) * 100
                rango_str = f"{int(start_h)}:{int((start_h%1)*60):02d}-{int(end_h)}:{int((end_h%1)*60):02d}"
                
                block_html = f"<div class='class-block teoria' style='top: {min_offset_perc}%; height: calc({height_perc}% - 4px);'><strong>{group.course_id}</strong><br>📖 Teoría<br>🕒 {rango_str}</div>"
                blocks_by_cell.setdefault((q, d, h_base), []).append(block_html)
                 
            # 2. Bloques de PRÁCTICAS
            for d_name, start_h, end_h in group.schedule:
                if d_name not in dias_idx: continue
                q = group.cuatrimestre
                d = dias_idx[d_name]
                h_base = int(start_h)
                
                duracion_minutos = (end_h - start_h) * 60
                min_offset_perc = ((start_h - h_base) * 60 / 60) * 100
                height_perc = (duracion_minutos / 60) * 100
                rango_str = f"{int(start_h)}:{int((start_h%1)*60):02d}-{int(end_h)}:{int((end_h%1)*60):02d}"
                
                block_html = f"<div class='class-block practica' style='top: {min_offset_perc}%; height: calc({height_perc}% - 4px);'><strong>{group.course_id}</strong><br>💻 {group.group_id} ({group.location})<br>🕒 {rango_str}</div>"
                blocks_by_cell.setdefault((q, d, h_base), []).append(block_html)

        for q in [1, 2]:
            html += f"""
            <div class="semester-container">
                <h3 class="semester-title">Cuatrimestre {q}</h3>
                <table>
                    <thead>
                        <tr><th class="time-col">Hora</th><th>L</th><th>M</th><th>X</th><th>J</th><th>V</th></tr>
                    </thead>
                    <tbody>
"""
            for h in horas_mostrar:
                html += f"<tr>\n<td class='time-col'>{h}:00</td>\n"
                for d in range(1, 6):
                    cell_content = "".join(blocks_by_cell.get((q, d, h), []))
                    html += f"<td>{cell_content}</td>\n"
                html += "</tr>\n"
                
            html += """
                    </tbody>
                </table>
            </div>
"""
        html += """
        </div>
    </div>
"""

    html += """
</body>
</html>
"""
    
    filepath = os.path.join(os.path.dirname(os.path.abspath(__file__)), filename)
    with open(filepath, "w", encoding="utf-8") as f:
        f.write(html)
        
    return filepath
