# Sistema de Gestión de Biblioteca

## Tecnologías usadas
* Python (Flask)
* MySQL (XAMPP)
* JWT (JSON Web Tokens para seguridad)
* Jinja2 (Herencia de plantillas)
* Bootstrap 5 (Diseño Frontend)

## Cómo ejecutar el proyecto
1. Clonar el repositorio.
2. Crear un entorno virtual: `python -m venv venv`
3. Activar el entorno virtual:
   * Windows: `venv\Scripts\activate`
   * Mac/Linux: `source venv/bin/activate`
4. Instalar las dependencias: `pip install flask flask-mysqldb flask-jwt-extended python-dotenv werkzeug`
5. Crear un archivo `.env` en la raíz con las siguientes variables:
   ```env
   DB_HOST=localhost
   DB_USER=root
   DB_PASSWORD=
   DB_NAME=biblioteca_api
   JWT_SECRET=mi_clave_secreta