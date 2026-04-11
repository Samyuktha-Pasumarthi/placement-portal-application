from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(100), unique = True, nullable = False)
    password = db.Column(db.String(200), nullable = False)
    role = db.Column(db.String(20), nullable = False)
    email = db.Column(db.String(100))
    contact = db.Column(db.String(20))
    resume = db.Column(db.String(200))  

    is_approved = db.Column(db.Boolean,default = False)
    is_active = db.Column(db.Boolean,  default = True)
    
    applications = db.relationship('Application', backref = 'student', lazy = True)
    drives_posted = db.relationship('Drive', backref = 'company', lazy=True)

class Drive(db.Model):
    __tablename__ = 'drive'
    id = db.Column(db.Integer, primary_key = True)
    company_name = db.Column(db.String(100), nullable = False)
    job_title =  db.Column(db.String(100), nullable = False)
    description = db.Column(db.Text, nullable = False)
    salary = db.Column(db.Integer)
    location = db.Column(db.String(100))

    is_approved = db.Column(db.Boolean, default = False)
    is_completed = db.Column(db.Boolean, default=False)
    
    company_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id')
    )

    applications = db.relationship('Application', backref = 'drive', lazy = True)

class Application(db.Model):
    __tablename__ = 'application'

    id = db.Column(db.Integer, primary_key=True)

    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'))

    name = db.Column(db.String(100))
    department = db.Column(db.String(100))
    contact = db.Column(db.String(20))
    email = db.Column(db.String(100))
    cgpa = db.Column(db.Float)
    drive_name = db.Column(db.String(100))

    status = db.Column(db.String(50), default="Applied")

    __table_args__ = (
        db.UniqueConstraint('student_id', 'drive_id', name='unique_application'),
    )

class Placement(db.Model):
    __tablename__ = 'placement'

    id = db.Column(db.Integer, primary_key = True)

    student_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id')
    )

    drive_id = db.Column(
        db.Integer,
        db.ForeignKey('drive.id')
    )

    final_salary = db.Column(db.Integer)