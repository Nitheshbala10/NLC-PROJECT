from flask import Flask, render_template, request, redirect, url_for, flash
from flask_sqlalchemy import SQLAlchemy
from flask_login import LoginManager, UserMixin, login_user, login_required, logout_user, current_user
from werkzeug.security import generate_password_hash, check_password_hash
from datetime import datetime

app = Flask(__name__)
app.config.from_object('config.Config')

db = SQLAlchemy(app)
login_manager = LoginManager(app)
login_manager.login_view = 'login'


class User(UserMixin, db.Model):
    id = db.Column(db.Integer, primary_key=True)
    cpf = db.Column(db.String(11), unique=True, nullable=False)
    name = db.Column(db.String(100), nullable=False)
    password = db.Column(db.String(200), nullable=False)
    role = db.Column(db.String(20), nullable=False)  
    
    def set_password(self, password):
        self.password = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password, password)

class MaterialRequest(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    material_name = db.Column(db.String(100), nullable=False)
    quantity = db.Column(db.Integer, nullable=False)
    urgency = db.Column(db.String(10), nullable=False)  
    description = db.Column(db.Text, nullable=False)
    status = db.Column(db.String(20), default='pending')  
    request_date = db.Column(db.DateTime, default=datetime.utcnow)
    user_id = db.Column(db.Integer, db.ForeignKey('user.id'), nullable=False)
    user = db.relationship('User', backref=db.backref('requests', lazy=True))

@login_manager.user_loader
def load_user(user_id):
    return User.query.get(int(user_id))

# Routes
@app.route('/')
def home():
    return redirect(url_for('login'))

@app.route('/login', methods=['GET', 'POST'])
def login():
    if current_user.is_authenticated:
        if current_user.role == 'admin':
            return redirect(url_for('admin_dashboard'))
        else:
            return redirect(url_for('user_dashboard'))
    
    if request.method == 'POST':
        cpf_input = request.form.get('cpf')
        cpf = ''.join(filter(str.isdigit, cpf_input)) if cpf_input else ''
        password = request.form.get('password')
        role = request.form.get('role')
        
        if not cpf or len(cpf) <= 3:
            flash('CPF must be atleast 4 digits', 'danger')
            return render_template('login.html')
        
        user = User.query.filter_by(cpf=cpf, role=role).first()
        
        if user and user.check_password(password):
            login_user(user)
            flash('Logged in successfully!', 'success')
            if user.role == 'admin':
                return redirect(url_for('admin_dashboard'))
            else:
                return redirect(url_for('user_dashboard'))
        else:
            flash('Invalid CPF, password, or role.', 'danger')
    
    return render_template('login.html')

@app.route('/logout')
@login_required
def logout():
    logout_user()
    return redirect(url_for('login'))

@app.route('/user/dashboard/')
@login_required
def user_dashboard():
    if current_user.role != 'user':
        return redirect(url_for('admin_dashboard'))
    return render_template('user_dashboard.html', user=current_user)

@app.route('/admin/dashboard/')
@login_required
def admin_dashboard():
    if current_user.role != 'admin':
        return redirect(url_for('user_dashboard'))
    
    pending_requests = MaterialRequest.query.filter_by(status='pending').all()
    return render_template('admin_dashboard.html', requests=pending_requests)

@app.route('/request/material', methods=['GET', 'POST'])
@login_required
def request_material():
    if current_user.role != 'user':
        return redirect(url_for('admin_dashboard'))
    
    if request.method == 'POST':
        material_name = request.form.get('material_name')
        quantity = request.form.get('quantity')
        urgency = request.form.get('urgency')
        description = request.form.get('description')
        
        if not all([material_name, quantity, urgency, description]):
            flash('Please fill all fields.', 'danger')
        else:
            try:
                quantity = int(quantity)
                if quantity <= 0:
                    flash('Quantity must be positive.', 'danger')
                else:
                    new_request = MaterialRequest(
                        material_name=material_name,
                        quantity=quantity,
                        urgency=urgency,
                        description=description,
                        user_id=current_user.id
                    )
                    db.session.add(new_request)
                    db.session.commit()
                    flash('Material request submitted successfully!', 'success')
                    return redirect(url_for('user_dashboard'))
            except ValueError:
                flash('Quantity must be a number.', 'danger')
    
    return render_template('request_material.html')

@app.route('/request/history/')
@login_required
def request_history():
    if current_user.role == 'admin':
        requests = MaterialRequest.query.order_by(MaterialRequest.request_date.asc()).all()
    else:
        requests = MaterialRequest.query.filter_by(
            user_id=current_user.id
        ).order_by(
            MaterialRequest.request_date.desc()
        ).all()
    
    return render_template('request_history.html', requests=requests)

@app.route('/admin/approve/<int:request_id>')
@login_required
def approve_request(request_id):
    if current_user.role != 'admin':
        return redirect(url_for('user_dashboard'))
    
    material_request = MaterialRequest.query.get_or_404(request_id)
    material_request.status = 'approved'
    db.session.commit()
    flash('Request approved successfully!', 'success')
    return redirect(url_for('admin_dashboard'))

@app.route('/admin/reject/<int:request_id>')
@login_required
def reject_request(request_id):
    if current_user.role != 'admin':
        return redirect(url_for('user_dashboard'))
    
    material_request = MaterialRequest.query.get_or_404(request_id)
    material_request.status = 'rejected'
    db.session.commit()
    flash('Request rejected.', 'info')
    return redirect(url_for('admin_dashboard'))


def create_tables():
    with app.app_context():
        db.create_all()
        
        admin_cpf = '0001'
        if not User.query.filter_by(cpf=admin_cpf).first():
            admin = User(
                cpf=admin_cpf,
                name='Adam',
                role='admin'
            )
            admin.set_password('admin123')
            db.session.add(admin)
            db.session.commit()
            print(f"Admin user created. CPF: {admin_cpf}, Password: admin123")


        admin_cpf1 = '0002'
        if not User.query.filter_by(cpf=admin_cpf1).first():
            admin1 = User(
                cpf=admin_cpf1,
                name='Suresh',
                role='admin'
            )
            admin1.set_password('admin123')
            db.session.add(admin1)
            db.session.commit()
            print(f"Admin user created. CPF: {admin_cpf1}, Password: admin123")



        admin_cpf2 = '0003'
        if not User.query.filter_by(cpf=admin_cpf2).first():
            admin2 = User(
                cpf=admin_cpf2,
                name='Ramesh',
                role='admin'
            )
            admin2.set_password('admin123')
            db.session.add(admin2)
            db.session.commit()
            print(f"Admin user created. CPF: {admin_cpf2}, Password: admin123")
        
  
        user_cpf = '1001'
        if not User.query.filter_by(cpf=user_cpf).first():
            user = User(
                cpf=user_cpf,
                name='Sample User',
                role='user'
            )
            user.set_password('user123')
            db.session.add(user)
            db.session.commit()
            print(f"Sample user created. CPF: {user_cpf}, Password: user123")


        user_cpf1 = '1002'
        if not User.query.filter_by(cpf=user_cpf1).first():
            user1 = User(
                cpf=user_cpf1,
                name='Sayan',
                role='user'  
            )
            user1.set_password('user123')
            db.session.add(user1)
            db.session.commit()
            print(f"Sample user created. CPF: {user_cpf1}, Password: user123")


        user_cpf2 = '1003'
        if not User.query.filter_by(cpf=user_cpf2).first():
            user2 = User(
                cpf=user_cpf2,
                name='Nithesh',
                role='user'
            )
            user2.set_password('user123')
            db.session.add(user2)
            db.session.commit()
            print(f"Sample user created. CPF: {user_cpf}, Password: user123")

        user_cpf3 = '1004'
        if not User.query.filter_by(cpf=user_cpf3).first():
            user3 = User(
                cpf=user_cpf3,
                name='Nijanthan',
                role='user'
            )
            user3.set_password('user123')
            db.session.add(user3)
            db.session.commit()
            print(f"Sample user created. CPF: {user_cpf}, Password: user123")




if __name__ == '__main__':
    create_tables()
    app.run(debug=True)