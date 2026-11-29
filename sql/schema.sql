-- Fragrance Semantic Search Using PostgreSQL and pgvector
-- Part 1 - Building the Schema

CREATE EXTENSION IF NOT EXISTS vector;

-- Represents a fragrance house or brand (e.g., Tom Ford, Initio)
CREATE TABLE house (
    house_id VARCHAR(100),
    name VARCHAR(200) NOT NULL,
    founded INTEGER,
    country VARCHAR(100),
    type VARCHAR(50),
    overview TEXT,
    url TEXT,

    CONSTRAINT pk_house PRIMARY KEY (house_id),

    CONSTRAINT chk_house_founded
        CHECK (founded > 0)
);

-- Represents a perfume that belongs to a single house
CREATE TABLE perfume (
    perfume_id VARCHAR(200),
    house_id VARCHAR(100) NOT NULL,
    name VARCHAR(200) NOT NULL,
    release_year INTEGER,
    concentration VARCHAR(100),
    family VARCHAR(100),
    secondary_family VARCHAR(100),
    character TEXT,
    description TEXT,
    url TEXT,
    embedding vector(384),

    CONSTRAINT pk_perfume PRIMARY KEY (perfume_id),

    CONSTRAINT fk_perfume_house FOREIGN KEY (house_id)
        REFERENCES house (house_id) ON DELETE NO ACTION,

    CONSTRAINT chk_perfume_release_year
        CHECK (release_year > 0),
    
    CONSTRAINT chk_concentration
        CHECK (concentration IN ('eau-de-parfum', 'eau-de-toilette', 'parfum',
            'eau-de-cologne', 'extrait', 'elixir'))
);

-- Represents a single perfume note (e.g., ambergris, tobacco, vanilla, oakmoss).
-- A perfume has many notes
CREATE TABLE perfume_note (
    perfume_id VARCHAR(200),
    note TEXT NOT NULL,

    CONSTRAINT pk_perfume_note PRIMARY KEY (perfume_id, note),
    
    CONSTRAINT fk_note_perfume FOREIGN KEY (perfume_id)
        REFERENCES perfume (perfume_id) ON DELETE CASCADE
);
