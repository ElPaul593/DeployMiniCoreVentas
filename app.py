# app.py
from flask import Flask, request
from utils.database import db
from flask_migrate import Migrate
import os, sqlite3

# === Rutas absolutas (evita confusiones de cwd) ===
BASE_DIR = os.path.abspath(os.path.dirname(__file__))
DB_PATH = os.path.join(BASE_DIR, "db.sqlite3")
SQL_PATH = os.path.join(BASE_DIR, "data.sql")

app = Flask(__name__)


@app.context_processor
def inject_version():
    return {"app_version": os.environ.get("APP_VERSION", "v1")}


@app.get("/version")
def version():
    return os.environ.get("APP_VERSION", "v1"), 200


@app.before_request
def simulate_failure():
    if os.environ.get("SIMULATE_ERROR") == "true" and request.path == "/" and request.method == "POST":
        return "Error simulado al consultar comisiones", 500

# URI ABSOLUTA (usa / incluso en Windows)
app.config["SQLALCHEMY_DATABASE_URI"] = f"sqlite:///{DB_PATH.replace(os.sep, '/')}"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False
app.config["SECRET_KEY"] = os.environ.get("FLASK_SECRET_KEY", "dev")
# app.config["SQLALCHEMY_ECHO"] = True  # (opcional) ver SQL en consola

db.init_app(app)
migrate = Migrate(app, db)

print(">>> DB_PATH       :", DB_PATH)
print(">>> DATA SQL PATH :", SQL_PATH)
print(">>> DB URI        :", app.config["SQLALCHEMY_DATABASE_URI"])

# Importar MODELOS ANTES de crear tablas
from models.vendedor import Vendedor
from models.venta import Venta
from models.regla import Regla

def list_tables():
    if os.path.exists(DB_PATH):
        with sqlite3.connect(DB_PATH) as conn:
            rows = conn.execute("SELECT name FROM sqlite_master WHERE type='table' ORDER BY name").fetchall()
        return [r[0] for r in rows]
    return []

def ensure_schema_and_seed():
    """
    - Crea las tablas con SQLAlchemy (si no existen), incluso si la BD ya existe.
    - Si 'vendedores' existe pero está vacía y hay data.sql, intenta cargarlo una sola vez.
    - Muestra en consola las tablas detectadas.
    """
    # Crea tablas sí o sí a partir de los modelos
    db.create_all()

    # Log de tablas
    tablas = list_tables()
    print("[init] Tablas detectadas:", tablas)

    # Si existe 'vendedores' pero está vacía y tenemos data.sql, sembramos
    try:
        with sqlite3.connect(DB_PATH) as conn:
            conn.execute("PRAGMA foreign_keys = ON;")
            tbl_exists = conn.execute(
                "SELECT 1 FROM sqlite_master WHERE type='table' AND name='vendedores'"
            ).fetchone() is not None

            if tbl_exists:
                count = conn.execute("SELECT COUNT(*) FROM vendedores").fetchone()[0]
                if count == 0 and os.path.exists(SQL_PATH):
                    print("[init] 'vendedores' vacío. Cargando data.sql ...")
                    try:
                        with open(SQL_PATH, "r", encoding="utf-8") as f:
                            script = f.read()
                        conn.executescript(script)
                        print("[init] OK: data.sql cargado.")
                        print("[init] Tablas tras data.sql:", list_tables())
                    except Exception as e:
                        print(f"[init] Aviso: no se pudo ejecutar data.sql: {e}")
    except Exception as e:
        print(f"[init] ERROR verificando/sembrando: {e}")

# Asegura esquema ANTES de registrar blueprints
with app.app_context():
    ensure_schema_and_seed()

# Registra blueprints después de asegurar el esquema
from controllers.venta_controller import main_blueprint
app.register_blueprint(main_blueprint)

if __name__ == "__main__":
    app.run(debug=True)
