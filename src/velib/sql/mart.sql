-- Couche « mart » : ce que lisent les tableaux de bord.
CREATE SCHEMA IF NOT EXISTS mart;

-- Une ligne par station, par jour et par heure (heure de Paris).
-- L'état de chaque station est échantillonné toutes les 10 minutes :
-- samples = nombre d'échantillons, donc samples * 10 = minutes observées.
CREATE TABLE IF NOT EXISTS mart.station_hourly (
    day                  date             NOT NULL,
    hour                 smallint         NOT NULL CHECK (hour BETWEEN 0 AND 23),
    station_code         text             NOT NULL,
    samples              integer          NOT NULL,
    empty_samples        integer          NOT NULL,  -- 0 vélo disponible
    full_samples         integer          NOT NULL,  -- 0 place libre
    avg_bikes            double precision NOT NULL,
    avg_mechanical       double precision NOT NULL,
    avg_ebike            double precision NOT NULL,
    avg_fill_rate        double precision,           -- vélos / (vélos + places libres)
    PRIMARY KEY (day, hour, station_code)
);

-- Version actuelle de chaque station, avec sa zone déduite du code station :
-- les 2 premiers chiffres d'un code à 4-5 chiffres = arrondissement (01 à 20),
-- au-delà de 20 = commune hors Paris.
CREATE OR REPLACE VIEW mart.v_station AS
WITH courante AS (
    SELECT
        station_code, name, lat, lon, capacity,
        -- Le CASE protège la conversion : un code non numérique donne NULL au lieu d'une erreur.
        CASE WHEN station_code ~ '^[0-9]{4,5}$' THEN station_code::int / 1000 END AS prefixe
    FROM core.station
    WHERE valid_to IS NULL
)
SELECT
    station_code,
    name,
    lat,
    lon,
    capacity,
    CASE WHEN prefixe BETWEEN 1 AND 20 THEN prefixe::smallint END AS arrondissement,
    CASE
        WHEN prefixe = 1 THEN 'Paris 1er'
        WHEN prefixe BETWEEN 2 AND 20 THEN 'Paris ' || prefixe || 'e'
        ELSE 'Hors Paris'
    END AS zone
FROM courante;

-- Indicateur 1 : stations souvent vides (30 derniers jours, au moins 24 h observées).
CREATE OR REPLACE VIEW mart.v_stations_souvent_vides AS
SELECT
    h.station_code,
    s.name,
    s.zone,
    s.lat,
    s.lon,
    round(sum(h.samples) / 6.0, 1)                               AS heures_observees,
    round(100.0 * sum(h.empty_samples) / sum(h.samples), 1)      AS pct_temps_vide,
    round(100.0 * sum(h.full_samples) / sum(h.samples), 1)       AS pct_temps_pleine
FROM mart.station_hourly AS h
LEFT JOIN mart.v_station AS s USING (station_code)
WHERE h.day >= current_date - 30
GROUP BY h.station_code, s.name, s.zone, s.lat, s.lon
HAVING sum(h.samples) >= 6 * 24;

-- Indicateur 2 : heures de pointe. Moins il y a de vélos en station, plus il y en a en circulation.
CREATE OR REPLACE VIEW mart.v_heures_pointe AS
WITH reseau AS (
    SELECT day, hour, sum(avg_bikes) AS velos_en_station
    FROM mart.station_hourly
    WHERE day >= current_date - 30
    GROUP BY day, hour
),
moyenne AS (
    SELECT
        CASE WHEN extract(isodow FROM day) >= 6 THEN 'week-end' ELSE 'semaine' END AS type_jour,
        hour AS heure,
        avg(velos_en_station) AS velos_en_station
    FROM reseau
    GROUP BY 1, 2
)
SELECT
    type_jour,
    heure,
    round(velos_en_station)                                                        AS velos_en_station,
    round(max(velos_en_station) OVER (PARTITION BY type_jour) - velos_en_station)  AS velos_en_circulation_estimes
FROM moyenne;

-- Indicateur 3 : taux de remplissage par arrondissement et par heure (30 derniers jours).
CREATE OR REPLACE VIEW mart.v_remplissage_arrondissement AS
SELECT
    coalesce(s.zone, 'Inconnue')                 AS zone,
    s.arrondissement,
    h.hour                                       AS heure,
    round((100 * avg(h.avg_fill_rate))::numeric, 1) AS pct_remplissage,
    count(DISTINCT h.station_code)               AS nb_stations
FROM mart.station_hourly AS h
LEFT JOIN mart.v_station AS s USING (station_code)
WHERE h.day >= current_date - 30
GROUP BY 1, 2, 3;

-- Droits de lecture pour Metabase, si le rôle existe (créé une fois par l'administrateur).
DO $$
BEGIN
    IF EXISTS (SELECT 1 FROM pg_roles WHERE rolname = 'metabase_reader') THEN
        GRANT USAGE ON SCHEMA mart TO metabase_reader;
        GRANT SELECT ON ALL TABLES IN SCHEMA mart TO metabase_reader;
    END IF;
END
$$;