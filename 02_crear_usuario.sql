-- MySQL 8.4 LTS; ejecutar como administrador una sola vez.
-- Guardar la contrasena generada y copiarla a DB_PASSWORD del .env local.
CREATE USER 'control_tareas_app'@'localhost' IDENTIFIED BY RANDOM PASSWORD;
