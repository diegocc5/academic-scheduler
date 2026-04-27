# Academic Schedule Optimizer (UVigo)

Un motor de optimización en Python diseñado para automatizar la asignación de grupos de prácticas universitarias, minimizando conflictos horarios y respetando las preferencias de sede de los alumnos.

## 🚀 Características Principales

- **Algoritmo Round-Robin Justo:** Evita que los últimos alumnos en ser procesados se queden solo con los "sobras", repartiendo las asignaturas más escasas primero de forma equitativa.
- **Detección de Conflictos en Tiempo Real:** Valida solapamientos entre grupos de prácticas y entre teoría/práctica de la misma asignatura.
- **Restricciones de Negocio Avanzadas:** 
  - Soporte para múltiples sedes (Campus/Cidade).
  - Priorización de sede según el curso (ej. 4º curso fijado a Campus).
  - Coherencia de sede por año académico.
- **Reportes Visuales:** Genera calendarios interactivos en HTML con estadísticas globales de ocupación.

## 🛠️ Estructura del Proyecto

- `greedy_assignment.py`: Punto de entrada principal (orquestador).
- `models.py`: Definición de objetos `Student` y `Group`.
- `scheduler.py`: El "corazón" lógico con el algoritmo de asignación.
- `parser.py`: Lector de CSVs oficiales de la Universidad (formato Galego).
- `metrics.py`: Evaluador de la calidad de la asignación (tasa de éxito, cumplimiento de sedes).
- `render_html.py`: Generador del reporte visual.
- `generar_alumnos.py`: Script para simular miles de alumnos y estresar el sistema.

## 📊 Ejemplo de Uso

```bash
python greedy_assignment.py --groups C:\ruta\tus_horarios.csv --students alumnos_masivos.csv
```

## ⚠️ Nota sobre Privacidad
Este repositorio no contiene datos reales de alumnos ni horarios oficiales completos por motivos de privacidad. Utiliza los generadores incluidos para realizar pruebas con datos sintéticos.
