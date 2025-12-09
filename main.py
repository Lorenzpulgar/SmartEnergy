from flask import Flask, render_template, request, redirect, url_for, flash, Response, stream_with_context, jsonify
from decouple import config
from werkzeug.security import generate_password_hash, check_password_hash
from flask_bcrypt import Bcrypt
from flask_login import LoginManager, login_user, logout_user, login_required, current_user, UserMixin
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
import json
import time
import random
import os

app = Flask(__name__)

# Configuración de base de datos SQLAlchemy (SQLite)
basedir = os.path.abspath(os.path.dirname(__file__))
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///' + os.path.join(basedir, 'ecosenses.db')
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
app.config['SECRET_KEY'] = config('SECRET_KEY', default='dev_key')

db = SQLAlchemy(app)
bcrypt = Bcrypt(app)

login_manager = LoginManager()
login_manager.init_app(app)
login_manager.login_view = 'iniciarsesion'

class Usuarios(UserMixin, db.Model):
    __tablename__ = 'usuarios'
    id = db.Column(db.Integer, primary_key=True)
    nombre = db.Column(db.String(50), unique=True, nullable=False)
    contraseña = db.Column(db.String(128), nullable=False)
    email = db.Column(db.String(50), unique=True, nullable=False)
    telefono = db.Column(db.String(50), nullable=False)
    fecha = db.Column(db.DateTime, default=datetime.now)

    def set_password(self, password):
        self.contraseña = bcrypt.generate_password_hash(password).decode('utf-8')

    def check_password(self, password):
        return bcrypt.check_password_hash(self.contraseña, password)

@login_manager.user_loader
def load_user(user_id):
    return Usuarios.query.get(int(user_id))

# Mock data generator since we don't have the MQTT source running
def _generate_mock_data():
    while True:
        # Simulate varying consumption
        corriente1 = round(random.uniform(0.5, 2.5), 2)
        potencia1 = round(corriente1 * 120, 2)
        consumo1 = round(potencia1 * 0.001, 4) # kWh accumulated sim

        corriente2 = round(random.uniform(0.3, 1.8), 2)
        potencia2 = round(corriente2 * 120, 2)
        consumo2 = round(potencia2 * 0.001, 4)

        now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")

        json_data = json.dumps({
            'fecha1': now, 'corriente1': corriente1,
            'potencia1': potencia1, 'consumo1': consumo1,
            'fecha2': now, 'corriente2': corriente2,
            'potencia2': potencia2, 'consumo2': consumo2,
            'fecha_total': time.strftime("%H:%M:%S"),
            'corriente_total': round(corriente1 + corriente2, 2),
            'potencia_total': round(potencia1 + potencia2, 2),
            'consumo_total': round(consumo1 + consumo2, 4),
        })

        yield f"data:{json_data}\n\n"
        time.sleep(2) # Update every 2 seconds

@app.route('/datos_monitoreo')
def datos_monitoreo1():
    # Return a stream of mock data
    return Response(stream_with_context(_generate_mock_data()), mimetype='text/event-stream')

@app.route('/ai/recommendation')
@login_required
def ai_recommendation():
    # Simple rule-based "AI"
    # In a real scenario, this would use a model to analyze historical data
    hour = datetime.now().hour
    suggestions = []

    if 6 <= hour < 18:
        suggestions = [
            "Aprovecha la luz solar: Abre las cortinas inteligentes y reduce la iluminación artificial.",
            "Producción solar óptima. Es buen momento para cargar baterías de respaldo.",
            "El sistema detecta bajo consumo. ¿Deseas activar el modo de mantenimiento?"
        ]
    else:
        suggestions = [
            "Modo nocturno activado. Se ha reducido la temperatura de la calefacción para ahorrar energía.",
            "Detectamos luces encendidas en áreas vacías. Sugerimos apagado automático.",
            "Consumo estable. El sistema de seguridad perimetral está activo."
        ]

    return jsonify({
        "message": random.choice(suggestions),
        "timestamp": datetime.now().isoformat()
    })

@app.route('/')
def login():
    if current_user.is_authenticated:
        return redirect(url_for('perfil'))
    return render_template('login.html')

@app.route('/registro', methods=['GET', 'POST'])
def registro():
    if current_user.is_authenticated:
        return redirect(url_for('perfil'))

    if request.method == 'POST':
        nombre = request.form.get('nombre')
        email = request.form.get('email')
        telefono = request.form.get('telefono')
        clave = request.form.get('clave')
        confirClave = request.form.get('confirClave')

        if clave != confirClave:
            flash('Las contraseñas no coinciden', 'error')
            return redirect(url_for('registro'))

        if Usuarios.query.filter_by(nombre=nombre).first():
             flash('El usuario ya existe', 'error')
             return redirect(url_for('registro'))

        nuevo_usuario = Usuarios(nombre=nombre, email=email, telefono=telefono)
        nuevo_usuario.set_password(clave)
        db.session.add(nuevo_usuario)
        db.session.commit()
        
        flash('Cuenta creada exitosamente. Ahora puedes iniciar sesión.', 'exito')
        return redirect(url_for('iniciarsesion'))

    return render_template('registro.html')


@app.route('/iniciarsesion', methods=['GET', 'POST'])
def iniciarsesion():
    if not current_user.is_authenticated:
        if request.method == 'POST':
            nombre = request.form.get('nombre')
            contraseña = request.form.get('clave')
            usuario = Usuarios.query.filter_by(nombre=nombre).first()

            if usuario and usuario.check_password(contraseña):
                login_user(usuario, remember=request.form.get('recordar'))
                return redirect('/perfil')
            else:
                flash('La contraseña o el usuario no coinciden', 'error')

        return render_template('login.html')
    return redirect('/perfil')

@app.route('/perfil', methods=['GET', 'POST'])
@login_required
def perfil():
    user = current_user
    return render_template('perfil.html', user=user)

@app.route('/salir')
@login_required
def salir():
    logout_user()
    return redirect('/')

@app.route('/dashboard')
@login_required
def monitoreo():
    return render_template('dashboard.html', user=current_user)

@app.route('/carga1')
@login_required
def carga1():
    return render_template('carga1.html')

@app.route('/carga2')
@login_required
def carga2():
    return render_template('carga2.html')

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True, port=5000)
