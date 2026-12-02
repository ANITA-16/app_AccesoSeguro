"""Crea el primer administrador desde consola (el registro web nunca crea admins)."""
from getpass import getpass

from app import create_app
from app.services import auth_service

app = create_app()

with app.app_context():
    username = input("Usuario admin: ").strip()
    email = input("Correo: ").strip()
    password = getpass("Contraseña: ")
    errors = auth_service.register(username, email, password, getpass("Repite la contraseña: "), role="admin")
    print("\n".join(errors) if errors else "Administrador creado correctamente.")
