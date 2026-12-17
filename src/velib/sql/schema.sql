CREATE SCHEMA IF NOT EXISTS raw;
CREATE SCHEMA IF NOT EXISTS core;

CREATE TABLE IF NOT EXISTS raw.api_payload (
    feed          text        NOT NULL,  -- 'station_status' ou 'station_information'
    last_updated  timestamptz NOT NULL,  -- horodatage fourni par l'API
    fetched_at    timestamptz NOT NULL DEFAULT now(),
    payload       jsonb       NOT NULL,
    PRIMARY KEY (feed, last_updated)
);

CREATE TABLE IF NOT EXISTS core.station_status (
    station_id bigint NOT NULL,
    station_code text NOT NULL,
    bikes_available integer NOT NULL,
    mechanical_available integer NOT NULL,
    ebike_available integer NOT NULL,
    docks_available integer NOT NULL,
    is_installed boolean NOT NULL,
    is_renting boolean NOT NULL,
    is_returning boolean NOT NULL,
    last_reported timestamptz NOT NULL,
    PRIMARY KEY (station_code, last_reported)
);

CREATE TABLE IF NOT EXISTS core.station (
    station_code  text             NOT NULL,
    station_id    bigint           NOT NULL,
    name          text             NOT NULL,
    lat           double precision NOT NULL,
    lon           double precision NOT NULL,
    capacity      integer          NOT NULL,
    valid_from    timestamptz      NOT NULL,
    valid_to      timestamptz,
    PRIMARY KEY (station_code, valid_from)
);

CREATE UNIQUE INDEX IF NOT EXISTS station_one_current_version
    ON core.station (station_code) WHERE valid_to IS NULL;