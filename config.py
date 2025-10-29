import os

class Config:
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'clave_super_secreta'
    DATABASE = os.path.join(os.path.abspath(os.path.dirname(__file__)), 'tareas.db')
