from flask import Flask, render_template, request, redirect, url_for
from flask_sqlalchemy import SQLAlchemy
from datetime import datetime

app = Flask(__name__)
app.config['SECRET_KEY'] = 'bisiklet_rehberi_32'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///bisiklet_rehberi.db'
db = SQLAlchemy(app)

# --- VERİTABANI MODELLERİ (Kayıt tutma burası üzerinden yapılır) ---
class UserRecord(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    email = db.Column(db.String(120), nullable=False)
    inseam = db.Column(db.Float)
    bike_type = db.Column(db.String(50))
    result = db.Column(db.Float)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow) # Kayıt zamanı

class Trainer(db.Model):
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    specialty = db.Column(db.String(100))
    contact = db.Column(db.String(100))
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)

@app.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'POST':
        email = request.form.get('email')
        i = float(request.form.get('inseam'))
        b_type = request.form.get('type')
        
        # Bilimsel Hesaplama
        multi = 0.665 if b_type == 'Yol' else 0.685
        res = round(i * multi, 1)
        
        # VERİ TABANINA KAYIT (Burası her girişte sayı tutmanı sağlar)
        new_user = UserRecord(email=email, inseam=i, bike_type=b_type, result=res)
        db.session.add(new_user)
        db.session.commit()
        
        return render_template('index.html', res=res, b_type=b_type, total=UserRecord.query.count())
    
    return render_template('index.html', total=UserRecord.query.count())

@app.route('/hocalar', methods=['GET', 'POST'])
def trainers():
    if request.method == 'POST':
        new_trainer = Trainer(
            name=request.form.get('n'), 
            specialty=request.form.get('s'), 
            contact=request.form.get('c')
        )
        db.session.add(new_trainer)
        db.session.commit()
        return redirect(url_for('trainers'))
    
    return render_template('trainers.html', trainers=Trainer.query.all())

if __name__ == '__main__':
    with app.app_context():
        db.create_all()
    app.run(debug=True)