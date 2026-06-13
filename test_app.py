import pytest
from app import app, inicializar_db, asegurar_modelo

@pytest.fixture
def client():
    app.config["TESTING"] = True
    with app.test_client() as client:
        # Aseguramos que la base de datos y el modelo estén listos
        inicializar_db()
        asegurar_modelo()
        yield client

def login(client, username, password):
    """Función de utilidad para iniciar sesión en las pruebas."""
    return client.post("/login", data=dict(
        username=username,
        password=password
    ), follow_redirects=True)

def logout(client):
    """Función de utilidad para cerrar sesión en las pruebas."""
    return client.get("/logout", follow_redirects=True)

def test_login_exitoso(client):
    """Prueba que un usuario válido pueda iniciar sesión."""
    response = login(client, "admin", "admin123")
    assert response.status_code == 200
    # Verifica que aparezca el mensaje de éxito
    assert b"Bienvenido admin" in response.data

def test_login_fallido(client):
    """Prueba que un usuario con clave incorrecta reciba error."""
    response = login(client, "admin", "clavemala")
    assert b"Usuario o contrase\xc3\xb1a incorrectos" in response.data

def test_ruta_protegida(client):
    """Prueba que un usuario no logueado sea redirigido al intentar ver reportes."""
    response = client.get("/reportes", follow_redirects=True)
    assert b"Por favor, inicie" in response.data

def test_prediccion_ml():
    """Prueba directa a la función del modelo de Machine Learning."""
    from app import predecir_riesgo
    
    # Simulamos los datos de un trámite crítico
    datos_tramite = {
        "tipo_tramite": "Permiso de construccion",
        "area": "Obras privadas",
        "documentos_completos": "No",
        "num_derivaciones": 5,
        "dias_transcurridos": 20,
        "carga_area": "Alta"
    }
    
    riesgo, probabilidad = predecir_riesgo(datos_tramite)
    
    # Verificamos que el modelo devuelva una categoría de riesgo válida
    assert riesgo in ["Bajo", "Medio", "Alto"]
    
    # Verificamos que la probabilidad devuelta sea un número entre 0 y 1
    assert isinstance(probabilidad, float)
    assert 0.0 <= probabilidad <= 1.0
