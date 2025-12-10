-- PostgreSQL Version

DROP TABLE IF EXISTS player_skills CASCADE;
DROP TABLE IF EXISTS player_buildings CASCADE;
DROP TABLE IF EXISTS inventory CASCADE;
DROP TABLE IF EXISTS building CASCADE;
DROP TABLE IF EXISTS resource CASCADE;
DROP TABLE IF EXISTS skill CASCADE;
DROP TABLE IF EXISTS player CASCADE;

-- Core Player Table
CREATE TABLE player (
    id SERIAL PRIMARY KEY,
    name VARCHAR(80) NOT NULL,
    level INTEGER DEFAULT 1,
    exp INTEGER DEFAULT 0,
    str INTEGER DEFAULT 5,
    agi INTEGER DEFAULT 5,
    def INTEGER DEFAULT 5,
    luk INTEGER DEFAULT 5,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- Skills
CREATE TABLE skill (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) NOT NULL,
    base_damage INTEGER DEFAULT 5,
    energy_cost INTEGER DEFAULT 5,
    description TEXT
);

-- Player ↔ Skills junction
CREATE TABLE player_skills (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES player(id),
    skill_id INTEGER REFERENCES skill(id),
    level INTEGER DEFAULT 1
);

-- Resources
CREATE TABLE resource (
    id SERIAL PRIMARY KEY,
    name VARCHAR(40) UNIQUE NOT NULL,
    base_rate INTEGER DEFAULT 1
);

-- Inventory
CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES player(id),
    resource_id INTEGER REFERENCES resource(id),
    amount INTEGER DEFAULT 0
);

-- Buildings
CREATE TABLE building (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE NOT NULL,
    produces_resource INTEGER REFERENCES resource(id),
    base_output INTEGER DEFAULT 1,
    description TEXT
);

-- Player Owned Buildings
CREATE TABLE player_buildings (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES player(id),
    building_id INTEGER REFERENCES building(id),
    level INTEGER DEFAULT 1
);

-- =====================
-- Seed Data
-- =====================

INSERT INTO skill (name, base_damage, energy_cost, description) VALUES
('Dragon Fist', 12, 5, 'Powerful direct strike'),
('Shadow Step', 0, 3, 'Fast movement – avoids damage'),
('Phoenix Flame Palm', 18, 7, 'Burns enemy over time'),
('Iron Body', 0, 4, 'Boost defense temporarily');

INSERT INTO resource (name, base_rate) VALUES
('Wood', 1),
('Iron', 1),
('Crop', 1),
('Stone', 1);

INSERT INTO building (name, produces_resource, base_output, description) VALUES
('Woodcutter Hut', 1, 3, 'Produces wood'),
('Iron Mine', 2, 2, 'Extracts iron'),
('Farm Field', 3, 3, 'Produces crop'),
('Stone Quarry', 4, 2, 'Extracts stone');

INSERT INTO player (name, level, exp, str, agi, def, luk) VALUES
('Test Emperor', 1, 0, 7, 6, 5, 5);

INSERT INTO player_skills (player_id, skill_id, level) VALUES
(1, 1, 1);

INSERT INTO inventory (player_id, resource_id, amount) VALUES
(1, 1, 10),
(1, 2, 5),
(1, 3, 12),
(1, 4, 3);

INSERT INTO player_buildings (player_id, building_id, level) VALUES
(1, 1, 1);

ALTER TABLE player
RENAME COLUMN def TO defn;
ALTER TABLE player ADD COLUMN hp INTEGER DEFAULT 1000;
ALTER TABLE player ADD COLUMN max_hp INTEGER DEFAULT 1000;
ALTER TABLE player ADD COLUMN qi INTEGER DEFAULT 800;
ALTER TABLE player ADD COLUMN max_qi INTEGER DEFAULT 800;
ALTER TABLE player ADD COLUMN cultivation_stage INTEGER DEFAULT 1;
ALTER TABLE player ADD COLUMN cultivation_realm VARCHAR(50) DEFAULT 'Body Refining';
ALTER TABLE player ADD COLUMN spirit_stones INTEGER DEFAULT 0;

CREATE TABLE exploration_realm (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100),
    description TEXT,
    danger_level VARCHAR(50),
    entry_cost INTEGER,
    recommended_level INTEGER DEFAULT 1,
    reward_multiplier FLOAT DEFAULT 1.0,
    exp_gained INTEGER DEFAULT 100,
    item_drop_chance FLOAT DEFAULT 0.3,
    time_limit_minutes INTEGER DEFAULT 60,
    available BOOLEAN DEFAULT TRUE,
    available_until TIMESTAMP
);
INSERT INTO exploration_realm (
    name, description, danger_level, entry_cost, recommended_level,
    reward_multiplier, exp_gained, item_drop_chance, time_limit_minutes,
    available, available_until
) VALUES
-- Realm 1
('Body Refinement',
 'Temper your physical body to withstand the path ahead.',
 'Low', 
 50,   -- very low cost
 1,
 1.0,
 100,
 0.2,
 30,
 TRUE,
 NULL),

-- Realm 2
('Qi Gathering',
 'Absorb spiritual qi to strengthen your meridians.',
 'Low',
 200,
 5,
 1.5,
 200,
 0.3,
 45,
 TRUE,
 NULL),

-- Realm 3
('Foundation Establishment',
 'Lay a strong foundation for future breakthroughs.',
 'Medium',
 800,
 10,
 2.0,
 350,
 0.35,
 60,
 TRUE,
 NULL),

-- Realm 4
('Core Formation',
 'Condense qi into a powerful core inside your dantian.',
 'High',
 2000,
 20,
 3.0,
 500,
 0.40,
 75,
 TRUE,
 NULL),

-- Realm 5
('Nascent Soul',
 'Awaken a spiritual nascent soul within your consciousness.',
 'Extreme',
 5000,
 30,
 4.0,
 750,
 0.45,
 90,
 TRUE,
 NULL);

CREATE TABLE cultivation_realm (
    id SERIAL PRIMARY KEY,
    name VARCHAR(50) UNIQUE,
    "order" INTEGER,
    stages INTEGER DEFAULT 9,
    exp_per_stage INTEGER DEFAULT 100,
    hp_bonus INTEGER DEFAULT 50,
    qi_bonus INTEGER DEFAULT 40,
    reward_stones INTEGER DEFAULT 50
);
INSERT INTO cultivation_realm (name, "order") VALUES
('Body Refinement', 1),
('Qi Gathering', 2),
('Foundation Establishment', 3),
('Core Formation', 4),
('Nascent Soul', 5);

ALTER TABLE player ADD COLUMN current_city_id INTEGER;
ALTER TABLE player ADD COLUMN equipped_weapon_id INTEGER;

CREATE TABLE item (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    category VARCHAR(50) NOT NULL DEFAULT 'Material',
    rarity VARCHAR(50) DEFAULT 'Common',
    value INTEGER DEFAULT 10,
    hp_bonus INTEGER DEFAULT 0,
    qi_bonus INTEGER DEFAULT 0,
    str_bonus INTEGER DEFAULT 0,
    agi_bonus INTEGER DEFAULT 0,
    luk_bonus INTEGER DEFAULT 0,
    def_bonus INTEGER DEFAULT 0,
    description VARCHAR(255)
);

CREATE TABLE inventory (
    id SERIAL PRIMARY KEY,
    player_id INTEGER REFERENCES player(id) ON DELETE CASCADE,
    item_id INTEGER REFERENCES item(id),
    quantity INTEGER DEFAULT 1
);
INSERT INTO item (name, category, rarity, value)
VALUES
('Spirit Herb', 'Material', 'Common', 15),
('Iron Ore', 'Material', 'Common', 20),
('Low-Tier Qi Pill', 'Pill', 'Uncommon', 50);

INSERT INTO inventory (player_id, item_id, quantity)
VALUES
(1, 1, 5),
(1, 2, 3),
(1, 3, 1);

CREATE TABLE city (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL UNIQUE,
    description VARCHAR(255),
    required_realm VARCHAR(50) DEFAULT 'Body Refinement',
    recommended_level INTEGER DEFAULT 1,
    travel_cost INTEGER DEFAULT 10
);
INSERT INTO city (name, description, travel_cost)
VALUES
('Green Lotus Village', 'A quiet starter village.', 5),
('Jade Peak Town', 'Gateway to cultivation world.', 20),
('Azure Serpent City', 'Dangers lurk beneath the calm.', 50);

CREATE TABLE storage_ring (
    id SERIAL PRIMARY KEY,
    owner_id INTEGER REFERENCES player(id) ON DELETE CASCADE,
    name VARCHAR(100) DEFAULT 'Basic Storage Ring',
    unlimited BOOLEAN DEFAULT FALSE,
    capacity INTEGER DEFAULT 0
);
INSERT INTO storage_ring (owner_id, name, unlimited)
VALUES (1, 'Azure Void Ring', TRUE);
INSERT INTO item (name, category, rarity, value)
VALUES
('Basic Storage Ring', 'Accessory', 'Rare', 500),
('Azure Void Ring', 'Accessory', 'Epic', 5000);

ALTER TABLE inventory ADD COLUMN location VARCHAR(20) DEFAULT 'bag';
ALTER TABLE player ADD COLUMN equipped_ring_id INTEGER REFERENCES storage_ring(id);

CREATE TABLE alchemy_recipe (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    result_item_id INTEGER REFERENCES item(id),
    result_quantity INTEGER DEFAULT 1,
    required_realm VARCHAR(50) DEFAULT 'Body Refinement'
);

CREATE TABLE recipe_ingredient (
    id SERIAL PRIMARY KEY,
    recipe_id INTEGER REFERENCES alchemy_recipe(id) ON DELETE CASCADE,
    item_id INTEGER REFERENCES item(id),
    quantity_required INTEGER DEFAULT 1
);

CREATE TABLE market_item (
    id SERIAL PRIMARY KEY,
    item_id INTEGER REFERENCES item(id),
    price INTEGER DEFAULT 10,
    stock INTEGER DEFAULT 10
);

-- Craft: Low-Tier Qi Pill
INSERT INTO alchemy_recipe (name, result_item_id, result_quantity)
VALUES ('Low-Tier Qi Pill', 3, 1);  -- assuming item_id=3 is Qi Pill

INSERT INTO recipe_ingredient (recipe_id, item_id, quantity_required)
VALUES 
(1, 1, 2),  -- 2 × Spirit Herb
(1, 2, 1);  -- 1 × Iron Ore (placeholder reagent)
INSERT INTO market_item (item_id, price, stock)
VALUES
(1, 20, -1), -- Spirit Herb
(2, 35, -1), -- Iron Ore
(3, 120, 10), -- Qi Pill
(4, 500, 3), -- Basic Storage Ring
(5, 5000, 1); -- Azure Void Ring (unlimited)

ALTER TABLE inventory
ALTER COLUMN location SET DEFAULT 'bag';


