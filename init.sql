CREATE TABLE IF NOT EXISTS regulations (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP,
    update_at TIMESTAMP,
    is_active BOOLEAN,
    title TEXT,
    gtype VARCHAR(255),
    entity VARCHAR(255),
    external_link TEXT,
    rtype_id INTEGER,
    summary TEXT,
    classification_id INTEGER
);

CREATE TABLE IF NOT EXISTS dapper_regulations_regulations (
    id SERIAL PRIMARY KEY,
    created_at TIMESTAMP,
    update_at TIMESTAMP,
    is_active BOOLEAN,
    title TEXT,
    gtype VARCHAR(255),
    entity VARCHAR(255),
    external_link TEXT,
    rtype_id INTEGER,
    summary TEXT,
    classification_id INTEGER
);

CREATE TABLE IF NOT EXISTS regulations_component (
    id SERIAL PRIMARY KEY,
    regulations_id INTEGER,
    components_id INTEGER
);
