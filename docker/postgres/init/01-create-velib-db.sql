-- Exécuté automatiquement par Postgres au tout premier démarrage (volume vide).
CREATE USER velib WITH PASSWORD 'velib';
CREATE DATABASE velib OWNER velib;