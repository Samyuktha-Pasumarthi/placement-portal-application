from flask import Flask
from models import db, User, Drive, Application
from flask import render_template, request, redirect, session, url_for
from werkzeug.security import generate_password_hash, check_password_hash
import os
from werkzeug.utils import secure_filename


app = Flask(__name__)
app.secret_key = "supersecretkey"

app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///database.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False

db.init_app(app)

@app.route("/")
def home():
    return render_template('home.html')

@app.route("/register", methods=['GET', 'POST'])
def register():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        role = request.form['role']

        existing_user = User.query.filter_by(username = username).first()
        if existing_user:
            return "Username already exists"
        if role == "admin":
            return "You cannot register as admin"
        
        if role == "company":
            is_approved = False
        else:
            is_approved = True
        new_user = User(
            username = username,
            password = password,
            role = role
        )

        db.session.add(new_user)
        db.session.commit()

        return redirect(url_for('login'))
    
    return render_template("register.html")
   
@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']

        user = User.query.filter_by(username=username, password=password).first()

        if user and user.is_active:
            session.permanent = True
            session['user_id'] = user.id
            session['role'] = user.role
            if user.role == 'student':
                return redirect('/student')
            elif user.role == 'company':
                return redirect('/company')
            else:
                return redirect('/admin')
        return "Invalid Credentials"    
    
    return render_template('login.html')

@app.route('/student')
def student_dashboard():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/login')
    

    approved_companies = User.query.filter_by(
    role='company',
    is_approved=True,
    is_active=True).all()

    return render_template(
        'student_dashboard.html',
        approved_companies = approved_companies
    )

@app.route('/student/company/<int:id>')
def student_company_details(id):
    if 'role' not in session or session['role'] != 'student':
        return redirect('/login')

    company = User.query.get(id)

    drives = Drive.query.filter_by(
        company_id=id,
        is_approved=True,
        is_completed=False
    ).all()

    return render_template(
        'student_company_details.html',
        company=company,
        drives=drives
    )

@app.route('/apply/<int:drive_id>', methods=['GET', 'POST'])
def apply_drive(drive_id):

    if session.get('role') != 'student':
        return redirect('/login')

    drive = Drive.query.get(drive_id)

    if request.method == 'POST':
        student_id = session['user_id']

    
        existing = Application.query.filter_by(
            student_id=student_id,
            drive_id=drive_id
        ).first()

        if existing:
            return redirect('/student')

        new_app = Application(
            student_id=student_id,
            drive_id=drive_id,
            name=request.form['name'],
            department=request.form['department'],
            contact=request.form['contact'],
            email=request.form['email'],
            cgpa=float(request.form['cgpa']),
            drive_name=drive.job_title
        )

        db.session.add(new_app)
        db.session.commit()

        return redirect('/student')

    return render_template('apply_form.html', drive=drive)


@app.route('/student/history')
def history_student():
    if 'role' not in session or session['role'] != 'student':
        return redirect('/login')
    
    student_id = session['user_id']
    student = User.query.get(student_id)


    applications = Application.query.filter_by(
        student_id=student_id,

    ).all()

    return render_template(
        'student_history.html',
        applications = applications,
        student = student
    )




UPLOAD_FOLDER = 'static/resumes'
app.config['UPLOAD_FOLDER'] = UPLOAD_FOLDER

# create folder if not exists
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

@app.route('/student/edit-profile', methods=['GET', 'POST'])
def edit_profile():
    if session.get('role') != 'student':
        return redirect('/login')

    student = User.query.get(session['user_id'])

    if request.method == 'POST':
        # update basic details
        student.username = request.form.get('username')
        student.email = request.form.get('email')
        student.contact = request.form.get('contact')

        # handle resume upload
        file = request.files.get('resume')

        if file and file.filename != "":
            if file.filename.endswith('.pdf'):   # restrict to PDF
                filename = f"{student.id}_{secure_filename(file.filename)}"
                filepath = os.path.join(app.config['UPLOAD_FOLDER'], filename)
                file.save(filepath)

                student.resume = filepath

        db.session.commit()
        return redirect('/student')

    return render_template('edit_profile.html', student=student)
    



    
    



@app.route('/company')
def company_dashboard():
    if 'role' not in session or session['role'] != 'company':
        return redirect('/login')

    company_id = session['user_id']

    upcoming_drives = Drive.query.filter_by(
        company_id=company_id,
        is_completed=False,
        is_approved = True
    ).all()

    closed_drives = Drive.query.filter_by(
        company_id=company_id,
        is_completed=True
    ).all()
    
    return render_template(
        'company_dashboard.html',
        upcoming_drives = upcoming_drives,
        closed_drives = closed_drives
    )

@app.route('/create-drive', methods=['GET', 'POST'])
def create_drive():
    if 'role' not in session or session['role'] != 'company':
        return redirect('/login')
    
    company = User.query.get(session['user_id'])

    if not company.is_approved or not company.is_active:
        return "You are not allowed to create drives"


    if request.method == 'POST':
        if session['role'] != 'company':
            return "Unauthorized"
        job_title = request.form.get('job_title')
        description = request.form.get('description')
        salary = request.form.get('salary')
        location = request.form.get('location')

        new_drive = Drive(
            company_name=company.username,
            job_title=job_title,
            description=description,
            salary=salary,
            location=location,
            company_id=session['user_id'],
            is_approved=False,
            is_completed = False
        )

        db.session.add(new_drive)
        db.session.commit()

        return redirect('/company')

    return render_template('create_drive.html', role=session.get('role'))

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/login')

@app.route('/admin')
def admin_dashboard():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/login')
    
    search = request.args.get('search', '')

   
    students_list = User.query.filter(
        User.role == 'student',
        User.is_active == True,
        User.username.ilike(f"%{search}%")
    ).all()
    
    total_students = User.query.filter_by(role = 'student').count()
    total_companies = User.query.filter_by(
    role='company',
    is_approved=True,
    is_active=True).count()
    total_drives = Drive.query.count()
    total_applications = Application.query.count()
    applications_list = Application.query.all()
    
    approved_companies = User.query.filter(
    User.role == 'company',
    User.is_approved == True,
    User.is_active == True,
    User.username.ilike(f"%{search}%")
).all()
    
    pending_drives = Drive.query.join(User).filter(
    User.role == 'company',
    User.is_approved == True,
    User.is_active == True
).all()

    return render_template(
        'admin_dashboard.html',
        students = total_students,
        companies = total_companies,
        applications = total_applications,
        drives = total_drives,
        approvedcompanies = approved_companies,
        pending_drives = pending_drives,
        students_list = students_list,
        applications_list = applications_list,
        list = list
        )

@app.route('/admin/companies')
def manage_companies():
    if 'role' not in session or session['role'] != 'admin':
        return redirect('/login')
    
    pending = User.query.filter_by(role = 'company',is_approved = False, is_active = True).all()
    approved = User.query.filter_by(role = 'company',is_approved = True, is_active = True).all()
    blacklisted = User.query.filter_by(role  = 'company', is_active = False).all()
    
    return render_template('manage_companies.html',
                                pending = pending,
                                approved = approved,
                                blacklisted=blacklisted)


    

@app.route('/admin/approve/<int:id>')
def approve_company(id):
    company = User.query.get(id)
    company.is_approved = True
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/reject/<int:id>')
def reject_company(id):
    company = User.query.get(id)
    db.session.delete(company)
    db.session.commit()
    return redirect('/admin/companies')

@app.route('/admin/blacklist/<int:id>')
def blacklist_company(id):
    company = User.query.get(id)
    company.is_active = False
    company.is_approved = False
    db.session.commit()
    return redirect('/admin')

@app.route('/admin/approve-drive/<int:id>')
def approve_drive(id):
    drive = Drive.query.get(id)
    drive.is_approved = True
    drive.is_completed = False
    db.session.commit()
    return redirect('/admin')


@app.route('/admin/reject-drive/<int:id>')
def reject_drive(id):
    drive = Drive.query.get(id)
    db.session.delete(drive)
    db.session.commit()
    return redirect('/admin')

@app.route('/admin/mark-complete/<int:id>')
def admin_mark_complete(id):
    drive = Drive.query.get(id)
    drive.is_completed = True   
    db.session.commit()
    return redirect('/admin')

@app.route('/admin/blacklist-student/<int:id>')
def blacklist_student(id):
    if session.get('role') != 'admin':
        return redirect('/login')

    student = User.query.get(id)

    if student and student.role == 'student':
        student.is_active = False
        db.session.commit()

    return redirect('/admin')


@app.route('/company/mark-complete/<int:id>')
def company_mark_complete(id):
    drive = Drive.query.get(id)
    drive.is_completed = True   
    db.session.commit()
    return redirect('/company')

@app.route('/company/close-drive/<int:id>')
def close_drive(id):
    drive = Drive.query.get(id)
    db.session.delete(drive)
    db.session.commit()
    return redirect('/company')

@app.route('/company/view-details/<int:id>')
def view_details(id):
    if 'role' not in session:
        return redirect('/login')

    drive = Drive.query.get(id)

    applications = Application.query.filter_by(drive_id=id).all()

    return render_template(
        'application_details.html',
        drive=drive,
        applications=applications
    )

@app.route('/company/application/<int:id>')
def company_view_application(id):
    if 'role' not in session:
        return redirect('/login')

    application = Application.query.get(id)

    return render_template(
        'application_details_view.html',
        app=application,
        role=session.get('role')
    )

@app.route('/application/shortlist/<int:id>')
def shortlist_application(id):
    if session.get('role') != 'company':
        return redirect('/login')

    app_obj = Application.query.get(id)
    app_obj.status = "Shortlisted"

    db.session.commit()
    return redirect(request.referrer)

@app.route('/application/reject/<int:id>')
def reject_application(id):
    if session.get('role') != 'company':
        return redirect('/login')

    app_obj = Application.query.get(id)
    app_obj.status = "Rejected"

    db.session.commit()
    return redirect(request.referrer)

@app.route('/drive/<int:id>')
def view_drive(id):
    if 'role' not in session:
        return redirect('/login')

    drive = Drive.query.get(id)

    applied = False

    if session.get('role') == 'student':
        student_id = session['user_id']

        existing = Application.query.filter_by(
            student_id=student_id,
            drive_id=id
        ).first()

        if existing:
            applied = True

    return render_template(
        'create_drive.html',
        drive=drive,
        role=session.get('role'),
        applied=applied
    )




if __name__ =='__main__':
    with app.app_context():
        db.create_all()

        admin = User.query.filter_by(username = "admin").first()
        if not admin:
            new_admin = User(
                username = "admin",
                password= "admin123",
                role = "admin"
            )
            db.session.add(new_admin)
            db.session.commit()
            print("Default admin created")
    app.run(debug=True, use_reloader=False)