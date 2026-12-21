
from flask_sqlalchemy import SQLAlchemy
from flask_migrate import Migrate
from flask_cors import CORS

# Database connection and ORM
db = SQLAlchemy()

# Database migration management
migrate = Migrate()

# Cross-Origin Resource Sharing
cors = CORS()
