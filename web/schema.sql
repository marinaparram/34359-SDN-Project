DROP TABLE IF EXISTS users;
 
CREATE TABLE users (
  mac TEXT PRIMARY KEY,                            -- MAC (id of the host)
  password_hash TEXT NOT NULL                      -- hashed password
);
 
