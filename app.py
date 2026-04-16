import os
from flask import Flask, abort, render_template, redirect, url_for, request, flash
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
from flask_login import LoginManager, UserMixin, login_user, logout_user, login_required, current_user
import dotenv

import gemini

dotenv.load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv('SECRET_KEY')

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///tareas.db'
db = SQLAlchemy(app)
login_manager = LoginManager(app)
# evitar mensajes de login_manager
login_manager.login_message = None
login_manager.login_view = 'login'

class Usuario(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), unique=True, nullable=False)
    password = db.Column(db.String(200), nullable=False)

class Tarea(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(200), nullable=False)
    completada = db.Column(db.Boolean, default=False)
    usuario_id = db.Column(db.Integer, db.ForeignKey('usuario.id'), nullable=False)

with app.app_context():
    db.create_all()

@login_manager.user_loader
def cargar_usuario(id):
    return db.session.get(Usuario, id)

@app.route('/login/', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        nombre = request.form['nombre']
        password = request.form['password']
        usuario = db.session.scalar(db.select(Usuario).filter_by(nombre=nombre))
        if usuario and check_password_hash(usuario.password, password):
            login_user(usuario)
            return redirect(url_for('index'))
        flash('Nombre de usuario o contraseña incorrectos')
    return render_template('login.html')


@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))




@app.route('/', methods=['GET', 'POST'])
@login_required
def index():
    if request.method == 'POST':
        nombre_tarea = request.form['nombre_tarea']
        modo = request.form['modo']
        if modo.lower() == 'inteligente':
            try:
                respuesta = gemini.conectar_y_ejecutar_gemini(nombre_tarea)
                lista = [Tarea(nombre=tarea_automatica, usuario_id=current_user.id) for tarea_automatica in respuesta.split('\n')]
                db.session.add_all(lista)
            except Exception as e:
                flash(f'Error al generar la tarea inteligente: {str(e)}')
        else:    
            nueva = Tarea(nombre=nombre_tarea, usuario_id=current_user.id)
            db.session.add(nueva)
        db.session.commit()
    tareas = db.session.scalars(db.select(Tarea).filter_by(usuario_id=current_user.id).order_by(Tarea.id)).all()
    return render_template('principal.html', tareas=tareas)

@app.route('/eliminar/<int:id>', methods=['POST'])
@login_required
def eliminar(id):
    tarea = db.session.get(Tarea, id) or abort(404)
    db.session.delete(tarea)
    db.session.commit()
    flash(f'Tarea "{tarea.nombre}" eliminada correctamente.')
    return redirect(url_for('index'))


@app.route('/completar/<int:id>', methods=['POST'])
@login_required
def completar(id):
    tarea = db.session.get(Tarea, id) or abort(404)
    tarea.completada = not tarea.completada
    db.session.commit()
    return redirect(url_for('index'))

@app.route('/registro/', methods=['GET', 'POST'])
def registro():
    if request.method == 'POST':
        nombre = request.form['nombre']
        password = request.form['password']
        usuario_existente = db.session.scalar(db.select(Usuario).filter_by(nombre=nombre))
        if usuario_existente:
            flash(f'El nombre de usuario "{nombre}" ya está en uso. Por favor, elige otro.')
            return render_template('registro.html')
        else:
            password_hash = generate_password_hash(password)
            nuevo = Usuario(nombre=nombre, password=password_hash)
            db.session.add(nuevo)
            db.session.commit()
            flash(f'Usuario "{nuevo.nombre}" registrado correctamente.')
            return redirect(url_for('index'))
    return render_template('registro.html')

@app.route('/about/')
def about():
    return render_template('about.html')

if __name__ == '__main__':
    app.run(debug=True)
