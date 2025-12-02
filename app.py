from flask import Flask, render_template, request, redirect, url_for, flash, session
from flask_sqlalchemy import SQLAlchemy
from werkzeug.security import generate_password_hash, check_password_hash
import re

app = Flask(__name__)
app.config['SECRET_KEY'] = 'clave-secreta-sistema-contactos'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///contacts.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db = SQLAlchemy(app)

# Modelos de la base de datos
class User(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False)
    email = db.Column(db.String(120), unique=True, nullable=False)
    password = db.Column(db.String(120), nullable=False)
    contacts = db.relationship('Contact', backref='user', lazy=True)

class Contact(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    phone = db.Column(db.String(20), nullable=False)
    email = db.Column(db.String(100))
    address = db.Column(db.String(200))
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)

# Crear tablas
with app.app_context():
    db.create_all()

# Context processor para hacer disponible el usuario actual en todas las plantillas
@app.context_processor
def inject_user():
    user_data = {}
    if 'user_id' in session:
        user = User.query.get(session['user_id'])
        if user:
            user_data['current_user'] = user
    return user_data

# Función para validar email
def is_valid_email(email):
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return re.match(pattern, email) is not None

# Rutas de la aplicación
@app.route('/')
def index():
    if 'user_id' in session:
        return redirect(url_for('contacts'))
    return redirect(url_for('login'))

@app.route('/register', methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        email = request.form['email']
        password = request.form['password']
        confirm_password = request.form['confirm_password']
        
        # Validaciones
        errors = []
        
        if len(username) < 3:
            errors.append('El usuario debe tener al menos 3 caracteres')
        
        if not is_valid_email(email):
            errors.append('El email no tiene un formato válido')
        
        if len(password) < 6:
            errors.append('La contraseña debe tener al menos 6 caracteres')
        
        if password != confirm_password:
            errors.append('Las contraseñas no coinciden')
        
        # Verificar si el usuario o email ya existen
        if User.query.filter_by(username=username).first():
            errors.append('El nombre de usuario ya está en uso')
        
        if User.query.filter_by(email=email).first():
            errors.append('El email ya está registrado')
        
        if errors:
            for error in errors:
                flash(error, 'danger')
            return render_template('register.html')
        
        # Crear nuevo usuario
        hashed_password = generate_password_hash(password)
        new_user = User(username=username, email=email, password=hashed_password)
        
        db.session.add(new_user)
        db.session.commit()
        
        flash('¡Registro exitoso! Ahora puedes iniciar sesión.', 'success')
        return redirect(url_for('login'))
    
    return render_template('register.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        
        user = User.query.filter_by(username=username).first()
        
        if user and check_password_hash(user.password, password):
            session['user_id'] = user.id
            flash('¡Inicio de sesión exitoso!', 'success')
            return redirect(url_for('contacts'))
        else:
            flash('Usuario o contraseña incorrectos', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
def logout():
    session.pop('user_id', None)
    flash('Has cerrado sesión correctamente', 'info')
    return redirect(url_for('login'))

@app.route('/contacts')
def contacts():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    user_contacts = Contact.query.filter_by(user_id=session['user_id']).all()
    return render_template('contacts.html', contacts=user_contacts)

@app.route('/add_contact', methods=['GET', 'POST'])
def add_contact():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    if request.method == 'POST':
        name = request.form['name']
        phone = request.form['phone']
        email = request.form['email']
        address = request.form['address']
        
        # Validaciones básicas
        if not name or not phone:
            flash('Nombre y teléfono son campos obligatorios', 'danger')
            return render_template('add_contact.html')
        
        new_contact = Contact(
            name=name, 
            phone=phone, 
            email=email, 
            address=address,
            user_id=session['user_id']
        )
        
        db.session.add(new_contact)
        db.session.commit()
        
        flash('Contacto agregado exitosamente', 'success')
        return redirect(url_for('contacts'))
    
    return render_template('add_contact.html')

@app.route('/edit_contact/<int:contact_id>', methods=['GET', 'POST'])
def edit_contact(contact_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    contact = Contact.query.get_or_404(contact_id)
    
    # Verificar que el contacto pertenece al usuario
    if contact.user_id != session['user_id']:
        flash('No tienes permiso para editar este contacto', 'danger')
        return redirect(url_for('contacts'))
    
    if request.method == 'POST':
        contact.name = request.form['name']
        contact.phone = request.form['phone']
        contact.email = request.form['email']
        contact.address = request.form['address']
        
        db.session.commit()
        flash('Contacto actualizado exitosamente', 'success')
        return redirect(url_for('contacts'))
    
    return render_template('edit_contact.html', contact=contact)

@app.route('/delete_contact/<int:contact_id>')
def delete_contact(contact_id):
    if 'user_id' not in session:
        return redirect(url_for('login'))
    
    contact = Contact.query.get_or_404(contact_id)
    
    # Verificar que el contacto pertenece al usuario
    if contact.user_id != session['user_id']:
        flash('No tienes permiso para eliminar este contacto', 'danger')
        return redirect(url_for('contacts'))
    
    db.session.delete(contact)
    db.session.commit()
    flash('Contacto eliminado exitosamente', 'success')
    return redirect(url_for('contacts'))

if __name__ == '__main__':
    app.run(debug=True)