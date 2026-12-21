from api import create_app
from api.extensions import db
from sqlalchemy import text

app = create_app()

with app.app_context():
    try:
        with db.engine.connect() as connection:
            result = connection.execute(text("SELECT 1"))
            print("MySQL connection successful!")
            print("Test result:", result.scalar())

    except Exception as e:
        print("MySQL connection failed!")
        print(e)