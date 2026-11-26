
from getpass import getpass

from werkzeug.security import generate_password_hash

from app import create_app
from app.extensions import db
from app.models.admin import Admin


app = create_app()

with app.app_context():

    username = "campus_admin"

    # Check existing admin
    existing_admin = Admin.query.filter_by(
        username=username
    ).first()

    if existing_admin:
        print("Admin account already exists.")

    else:

        password = getpass("Enter admin password: ")
        confirm_password = getpass("Confirm admin password: ")

        if not password:
            print("Password cannot be empty.")

        elif password != confirm_password:
            print("Passwords do not match.")

        elif len(password) < 8:
            print("Password must contain at least 8 characters.")

        else:

            new_admin = Admin(
                username=username,
                password_hash=generate_password_hash(password),
                is_active=True
            )

            db.session.add(new_admin)
            db.session.commit()

            print("Admin account created successfully!")
            print("Username:", username)
