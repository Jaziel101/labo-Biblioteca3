import os
from dotenv import load_dotenv
from flask import Flask, request, jsonify, render_template, redirect, url_for
from flask_mysqldb import MySQL
from flask_jwt_extended import JWTManager, create_access_token, jwt_required, get_jwt
from werkzeug.security import check_password_hash

load_dotenv(override=True)

app = Flask(__name__)

# Conexion a la BD
app.config['MYSQL_HOST'] = os.environ['DB_HOST']
app.config['MYSQL_USER']= os.environ['DB_USER']
app.config['MYSQL_PASSWORD'] = os.environ['DB_PASSWORD']
app.config['MYSQL_DB'] = os.environ['DB_NAME']
app.config['MYSQL_CURSORCLASS'] = 'DictCursor'
app.config['JWT_SECRET_KEY'] = os.environ['JWT_SECRET']

mysql = MySQL(app)
jwt = JWTManager(app)

@app.route('/login')
def vista_login():
    return render_template('login.html')

@app.route('/libros')
def vista_libros():
    return render_template('lista_libros.html')

@app.route('/registrar-libro')
def vista_registrar():
    return render_template('registrar_libro.html')

@app.route('/buscar-libro')
def vista_buscar():
    return render_template('buscar_libro.html')

@app.route('/modificar-libro/<int:id>')
def vista_modificar(id):
    return render_template('modificar_libro.html', id=id)

@app.route('/prestamos')
def vista_prestamos():
    return render_template('prestamo.html')

@app.route('/api/login', methods = ['POST'])
def login():
    data = request.get_json()
    username = data.get('username')
    password = data.get('password')
    cursor = mysql.connection.cursor()
    sql = "SELECT * FROM usuario WHERE username = %s"
    cursor.execute(sql, (username,))
    usuario = cursor.fetchone()
    cursor.close()

    if usuario and check_password_hash(usuario['password_hash'], password):
        #token = create_access_token(identity=str(usuario['id_usuario']))
        token = create_access_token(identity=str(usuario['id_usuario']), additional_claims={"rol": usuario['rol']})
        return jsonify(access_token=token), 200
    return jsonify({"error": "Credenciales inválidas"}), 401
    #if username == 'admin' and password == '123':
    #    token = create_access_token(identity=username)
    #    return jsonify(access_token=token), 200
        #return jsonify({"token": "12345"})
    #return jsonify({"error": "Credenciales inválidas"}), 401

#@app.route('/')
#def inicio():
    #return f"Conexion  BD biblioteca funcionando!!!!"
#    return jsonify({"mensaje":"API Biblioteca funcionando"})

@app.route('/')
def inicio():
    return render_template('index.html')

@app.route('/api')
def api_info():
    return jsonify({"mensaje": "API Biblioteca funcionando"})

#GET/api/libros
@app.route('/api/libros', methods=['GET'])
@jwt_required()
def listar_libros():
    cursor = mysql.connection.cursor()
    #sql = "SELECT * FROM libros"
    #cursor.execute(sql)
    cursor.execute("SELECT * FROM libros")
    libros = cursor.fetchall()
    cursor.close()
    return jsonify(libros)

#GET/api/libros/<id>
@app.route('/api/libros/<int:id>', methods=['GET'])
@jwt_required()
def listar_libro(id):
    cursor = mysql.connection.cursor()
    #sql = "SELECT * FROM libros WHERE id = '%s'"
    #cursor.execute(sql, (id,))
    cursor.execute("SELECT * FROM libros WHERE id = %s", (id,))
    libro = cursor.fetchone()
    cursor.close()

    #if libro is None:
    #    return jsonify({"mensaje": "Libro no encontrado"}), 404

    if libro:
        return jsonify(libro)
    else:
        return jsonify({"mensaje": "Libro no encontrado"}), 404

#POST/api/libros
@app.route('/api/libros', methods=['POST'])
@jwt_required() #proteccion
def registrar_libro():
    rol = get_jwt()['rol']
    if rol != 'operador':
        return jsonify({"error": "Acceso denegado. Solo administradores pueden registrar libros."}), 403
    #token = request.headers.get('Authorization')
    #if token != 'Bearer 12345':
    #    return jsonify({"error": "Token de autorización inválido"}), 401

    #datos = request.get_json()
    datos = request.get_json(silent = True)
    titulo = datos.get('titulo')
    autor = datos.get('autor')
    stock = datos.get('stock')
    #anio_publicacion = datos.get('anio_publicacion')

    cursor = mysql.connection.cursor()
    sql = "INSERT INTO libros (titulo, autor, stock) VALUES (%s, %s, %s)"
    cursor.execute(sql, (titulo, autor, stock))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Libro registrado exitosamente"}), 201

#GET/api/prestamos
@app.route('/api/prestamos', methods=['GET'])
@jwt_required()
def listar_prestamos():
    cursor = mysql.connection.cursor()
    sql = """SELECT p.*, l.titulo AS libro 
             FROM prestamos p 
             JOIN libros l ON p.libro_id = l.id"""
    cursor.execute(sql)
    prestamos = cursor.fetchall()
    cursor.close()
    return jsonify(prestamos)

#GET/api/prestamos/<id>
@app.route('/api/prestamos/<int:id>', methods=['GET'])
@jwt_required()
def listar_prestamo(id):
    cursor = mysql.connection.cursor()
    cursor.execute("SELECT * FROM prestamos WHERE id = %s", (id,))
    prestamo = cursor.fetchone()
    cursor.close()

    if prestamo:
        return jsonify(prestamo)
    else:
        return jsonify({"mensaje": "Prestamo no encontrado"}), 404

#POST/api/prestamos
@app.route('/api/prestamos', methods=['POST'])
@jwt_required()
def registrar_prestamo():
    datos = request.get_json(silent = True)
    libro_id = datos.get('libro_id')
    estudiante = datos.get('estudiante')
    fecha_prestamo = datos.get('fecha_prestamo')
    estado = datos.get('estado', 'pendiente')
    fecha_devolucion = datos.get('fecha_devolucion')  # puede ser None

    cursor = mysql.connection.cursor()
    sql = """INSERT INTO prestamos (libro_id, estudiante, fecha_prestamo, estado, fecha_devolucion)
             VALUES (%s, %s, %s, %s, %s)"""
    cursor.execute(sql, (libro_id, estudiante, fecha_prestamo, estado, fecha_devolucion))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Prestamo registrado exitosamente"}), 201

#PUT modificar un libro con id
#PUT /api/libros/<id>
@app.route('/api/libros/<int:id>', methods = ['PUT'])
@jwt_required()
def modificar_libro(id):
    datos = request.get_json(silent=True)
    titulo = datos.get('titulo')
    autor = datos.get('autor')
    stock = datos.get('stock')

    cursor = mysql.connection.cursor()
    sql = "UPDATE libros SET titulo = %s, autor = %s, stock = %s WHERE id = %s"
    cursor.execute(sql, (titulo, autor, stock, id))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Libro modificado exitosamente", "id": id}), 200

@app.route('/api/libros/<int:id>', methods = ['DELETE'])
@jwt_required()
def eliminar_libro(id):
    cursor = mysql.connection.cursor()
    sql = "SELECT count(*) FROM prestamos WHERE libro_id = %s"
    cursor.execute(sql, (id,))

    resultado = cursor.fetchone()
    total = resultado['count(*)']
    if total > 0:
        cursor.close()
        return jsonify({"error": "No se puede eliminar el libro, tiene prestamos asociados"}), 400

    sql = "DELETE FROM libros WHERE id = %s"
    cursor.execute(sql, (id,))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje": "Libro eliminado exitosamente", "id": id}), 200

# PATCH /api/prestamos/<id>
@app.route('/api/prestamos/<int:id>', methods = ['PATCH'])
@jwt_required()
def devolver_prestamos(id):
    #datos = request.get_json(silent=True)
    cursor = mysql.connection.cursor();

    sql="SELECT libro_id FROM prestamos WHERE id = %s"
    cursor.execute(sql,(id,))
    prestamo_inicial = cursor.fetchone()
    libro_id = prestamo_inicial['libro_id']

    sql = "SELECT id FROM libros WHERE id = %s FOR UPDATE"
    cursor.execute(sql,(libro_id,))

    sql = "SELECT estado FROM prestamos WHERE id = %s FOR UPDATE"
    cursor.execute(sql,(id,))

    prestamo = cursor.fetchone()

    if prestamo['estado'] == 'devuelto':
        mysql.connection.rollback()
        return jsonify({"error":"Pretamos ya devuelto"}),409

    sql = "UPDATE prestamos SET estado = 'devuelto', fecha_devolucion = NOW() WHERE id = %s "
    cursor.execute(sql, (id,))

    sql = "UPDATE libros SET stock = stock + 1 WHERE id = %s"
    cursor.execute(sql,(libro_id,))
    mysql.connection.commit()
    cursor.close()

    return jsonify({"mensaje":"Devolucion registrada correctamente", "id":id}),200 

if __name__ == '__main__':
    app.run(debug=True)