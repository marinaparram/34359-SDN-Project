DROP TABLE IF EXISTS users;
 
CREATE TABLE users (
  host TEXT PRIMARY KEY,                               -- host id: hX
  mac TEXT UNIQUE NOT NULL,                            -- MAC
  password_hash TEXT NOT NULL,                         -- hashed password
);
 
