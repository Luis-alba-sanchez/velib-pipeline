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