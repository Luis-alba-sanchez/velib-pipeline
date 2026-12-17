-- Exécuté automatiquement au tout premier démarrage (volume vide), après 01-create-velib-db.sql.
-- 1) Base interne de Metabase (ses questions, tableaux de bord, utilisateurs).
CREATE USER metabase WITH PASSWORD 'metabase';
CREATE DATABASE metabase OWNER metabase;

-- 2) Compte en lecture seule que Metabase utilise pour lire les indicateurs de la base velib.
CREATE USER metabase_reader WITH PASSWORD 'metabase_reader';
GRANT CONNECT ON DATABASE velib TO metabase_reader;