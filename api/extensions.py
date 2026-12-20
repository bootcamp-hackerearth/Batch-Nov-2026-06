from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

# Database extension
db = SQLAlchemy()

# Database migration extension
migrate = Migrate()

# Cross-origin resource sharing extension
cors = CORS()