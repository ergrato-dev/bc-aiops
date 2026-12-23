CREATE TABLE IF NOT EXISTS incidents (
    root_service text NOT NULL,
    root_name text NOT NULL,
    started_at timestamptz NOT NULL,
    ended_at timestamptz NOT NULL,
    alert_count integer NOT NULL CHECK (alert_count > 0),
    services text[] NOT NULL,
    CHECK (ended_at >= started_at)
    -- TODO 1: clave primaria que identifique un incidente aunque se cargue dos veces.
);

COMMENT ON TABLE incidents IS 'Incidentes que propone centinela a partir de las alertas (semana 02)';
COMMENT ON COLUMN incidents.root_service IS 'Servicio donde probablemente empezó el incidente';
-- TODO 1: describe las otras cinco columnas.
