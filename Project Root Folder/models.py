from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

class User(db.Model):
    __tablename__ = 'user'
    id = db.Column(db.Integer, primary_key = True)
    username = db.Column(db.String(100), unique = True, nullable = False)
    password = db.Column(db.String(200), nullable = False)
    role = db.Column(db.String(20), nullable = False)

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

    company_id = db.Column(
        db.Integer,
        db.ForeignKey('user.id')
    )

    applications = db.relationship('Application', backref = 'drive', lazy = True)

class Application(db.Model):
    __tablename__ = 'application'
    id = db.Column(db.Integer, primary_key = True)
    student_id = db.Column(db.Integer, db.ForeignKey('user.id'))
    drive_id = db.Column(db.Integer, db.ForeignKey('drive.id'))
    status = db.Column(db.String(50),default = "Applied")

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