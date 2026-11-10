import os
 
from flask import Flask
 
import db
 
app = Flask(__name__)
app.config["DATABASE"] = os.path.join(app.root_path, "auth.db")
db.init_app(app)




 
if __name__ == "__main__":
    app.run(host="127.0.0.1", port=8090, debug=True)