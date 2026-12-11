-- Ejecutar como administrador DESPUES de crear control_tareas_app.
GRANT ALL PRIVILEGES ON control_tareas.* TO 'control_tareas_app'@'localhost';
-- Sin privilegios globales ni GRANT OPTION.
-- En desarrollo, para ejecutar la suite de Django:
-- GRANT ALL PRIVILEGES ON test_control_tareas.* TO 'control_tareas_app'@'localhost';
-- No se requiere FLUSH PRIVILEGES.
