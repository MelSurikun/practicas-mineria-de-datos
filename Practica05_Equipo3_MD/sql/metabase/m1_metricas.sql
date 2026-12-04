-- Práctica 05, Equipo 3. Paso 7: métricas de los modelos y de las líneas base (M1).
--
-- Es una pregunta SQL del dashboard «P5 ML COVID» (scripts/metabase_dashboard.py). Las {{...}}
-- son variables de texto que Metabase reemplaza por el valor del filtro del dashboard. Lo que va
-- entre [[...]] solo se agrega si el filtro tiene un valor. Por eso este archivo no se corre en psql
-- tal cual.
--
-- Lee ml.metricas_modelo (evaluar.py): una fila por modelo, sobre los mismos 175,840 casos de prueba.
-- Primero los modelos, del mejor AUC ROC al peor. Al final las líneas base.
SELECT CASE m.dataset WHEN 'd1_edad_sexo' THEN 'D1 edad × sexo'
                    WHEN 'd2_edad_sexo_comorb' THEN 'D2 + comorbilidades'
                    WHEN 'd3_edad_sexo_comorb_entidad_mes' THEN 'D3 + entidad y mes'
                    WHEN 'd4_caso' THEN 'D4 casos (edad exacta)' ELSE '' END AS "Dataset",
       CASE m.modelo WHEN 'regresion_logistica' THEN 'Regresión logística'
                    WHEN 'arbol_decision' THEN 'Árbol de decisión'
                    WHEN 'random_forest' THEN 'Random forest'
                    WHEN 'tasa_del_cubo' THEN 'Línea base: tasa del cubo'
                    WHEN 'siempre_negativo' THEN 'Línea base: siempre negativo' END AS "Modelo",
       round(m.accuracy::numeric, 3) AS "Accuracy",
       round(m.precision::numeric, 3) AS "Precision",
       round(m.recall::numeric, 3) AS "Recall",
       round(m.f1::numeric, 3) AS "F1",
       round(m.auc_roc::numeric, 3) AS "AUC ROC",
       round(m.auc_pr::numeric, 3) AS "AUC PR",
       round(m.marcados_pct::numeric, 2) AS "Marcados (%)",
       round(m.segundos_entrenamiento::numeric, 2) AS "Entrenamiento (s)"
FROM ml.metricas_modelo m
WHERE m.objetivo = {{objetivo}}
  [[AND (m.modelo = {{modelo}} OR m.tipo = 'linea_base')]]
  [[AND (m.dataset = {{dataset}} OR m.dataset = 'ninguno')]]
ORDER BY m.tipo DESC, m.auc_roc DESC
