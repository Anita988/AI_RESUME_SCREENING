from flask import Flask,render_template,request,redirect,session
import os

from config import get_connection
from utils.resume_parser import extract_text
from utils.skill_extractor import extract_skills
from utils.matcher import calculate_match

app = Flask(__name__)

app.secret_key="secret123"

UPLOAD_FOLDER="uploads"
app.config["UPLOAD_FOLDER"]=UPLOAD_FOLDER


@app.route('/')
def index():
    return render_template('index.html')

@app.route('/registration')
def registration():
    return render_template('registration.html')


@app.route('/login_page')
def login_page():
    return render_template('user_login.html')

# LOGIN

@app.route("/login",methods=["GET","POST"])
def login():

    if request.method=="POST":

        email=request.form["email"]
        password=request.form["password"]

        conn=get_connection()
        cursor=conn.cursor()

        cursor.execute("""
        SELECT id,role FROM users
        WHERE email=%s AND password=%s
        """,(email,password))

        user=cursor.fetchone()

        if user:

            session["user_id"]=user[0]

            role=user[1]

          
            if role=="student":
                return redirect("/userdashboard")
            
            if role=="admin":
                return redirect("/admin_dashboard")

    return redirect("/")


@app.route("/admin_dashboard")
def admin_dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    # Total users
    cursor.execute("SELECT COUNT(*) FROM users")
    total_users = cursor.fetchone()[0]

    # Total jobs
    cursor.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = cursor.fetchone()[0]

    # Total applications
    cursor.execute("SELECT COUNT(*) FROM applications")
    total_applications = cursor.fetchone()[0]

    # Users table
    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    return render_template(
        "admin.html",
        users=users,
        total_users=total_users,
        total_jobs=total_jobs,
        total_applications=total_applications
    )
# REGISTER

@app.route("/register", methods=["GET","POST"])
def register():

    if request.method == "POST":

        name = request.form["name"]
        email = request.form["email"]
        password = request.form["password"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO users(name,email,password,role)
        VALUES(%s,%s,%s,%s)
        """,(name,email,password,'student'))

        conn.commit()

        return redirect("/login_page")   # go to login after register

    return render_template("register.html")   # FIXED


# COMPANY DASHBOARD

@app.route("/view_jobs")
def view_jobs():

    

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id,title,description,skills
    FROM jobs
    
    """)

    jobs = cursor.fetchall()

    return render_template("view_jobs.html",jobs=jobs)

@app.route("/delete_job/<int:job_id>")
def delete_job(job_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM jobs WHERE id=%s",(job_id,))

    conn.commit()

    return redirect("/view_jobs")

@app.route("/edit_job/<int:job_id>", methods=["GET","POST"])
def edit_job(job_id):

    conn = get_connection()
    cursor = conn.cursor()

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        skills = request.form["skills"]

        cursor.execute("""
        UPDATE jobs
        SET title=%s, description=%s, skills=%s
        WHERE id=%s
        """,(title,description,skills,job_id))

        conn.commit()

        return redirect("/view_jobs")

    cursor.execute("SELECT title,description,skills FROM jobs WHERE id=%s",(job_id,))
    job = cursor.fetchone()

    return render_template("edit_job.html",job=job,job_id=job_id)


# STUDENT DASHBOARD


@app.route('/profile')
def profile():
    return render_template('profile.html')

@app.route('/manageuser')
def manageuser():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users WHERE role='student'")
    users = cursor.fetchall()
    return render_template('manageuser.html' , users=users)

@app.route("/delete_user/<int:user_id>")
def delete_user(user_id):

    conn = get_connection()
    cursor = conn.cursor()

    # Optional: prevent deleting admin
    cursor.execute("SELECT role FROM users WHERE id=%s", (user_id,))
    role = cursor.fetchone()

    if role and role[0] == "admin":
        return "Cannot delete admin user"

    cursor.execute("DELETE FROM users WHERE id=%s", (user_id,))
    conn.commit()

    return redirect("/manageuser")

@app.route('/addjobs')
def addjobs():
    return render_template('addjobs.html')

@app.route("/add_job", methods=["GET","POST"])
def add_job():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        skills = request.form["skills"]

       

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO jobs(title,description,skills)
        VALUES(%s,%s,%s)
        """,(title,description,skills))

        conn.commit()

        return redirect("/admin_dashboard")

    return render_template("addjobs.html")


@app.route("/userdashboard")
def userdashboard():

    student_id = session["user_id"]

    conn = get_connection()
    cursor = conn.cursor()

    # Total jobs
    cursor.execute("SELECT COUNT(*) FROM jobs")
    total_jobs = cursor.fetchone()[0]

    # Applied jobs
    cursor.execute("""
    SELECT COUNT(*)
    FROM applications
    WHERE student_id=%s
    """,(student_id,))

    applied_jobs = cursor.fetchone()[0]

    return render_template(
        "userdashboard.html",
        total_jobs=total_jobs,
        applied_jobs=applied_jobs
    )

@app.route('/uploadresume')
def uploadresume():
    return render_template('uploadresume.html')

@app.route('/applyjobs')
def applyjobs():
    return render_template('applyjobs.html')

@app.route("/applicationhistory")
def application_history():

    student_id = session["user_id"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT jobs.title, applications.status
    FROM applications
    JOIN jobs ON applications.job_id = jobs.id
    WHERE applications.student_id=%s
    """,(student_id,))

    applications = cursor.fetchall()

    return render_template(
        "application_history.html",
        applications=applications
    )



# UPLOAD RESUME

@app.route("/upload_resume", methods=["GET","POST"])
def upload_resume():

    if request.method == "POST":

        file = request.files["resume"]

        filepath = os.path.join(app.config["UPLOAD_FOLDER"], file.filename)

        file.save(filepath)

        text = extract_text(filepath)

        skills = extract_skills(text)

        student_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO resumes(student_id,filename,skills)
        VALUES(%s,%s,%s)
        """,(student_id,file.filename,",".join(skills)))

        conn.commit()

        return redirect("/suggest_jobs")

    return render_template("upload_resume.html")


# SUGGEST JOBS

@app.route("/suggest_jobs")
def suggest_jobs():

    student_id = session["user_id"]

    conn = get_connection()
    cursor = conn.cursor()

    # Get resume skills
    cursor.execute("""
    SELECT skills FROM resumes
    WHERE student_id=%s
    ORDER BY id DESC LIMIT 1
    """,(student_id,))

    resume_skills = cursor.fetchone()[0]

    # Get jobs
    cursor.execute("""
    SELECT id, title, description
    FROM jobs
    """)

    jobs = cursor.fetchall()

    results = []

    for job in jobs:

        job_id = job[0]

        score = calculate_match(resume_skills, job[2])

        # Check if already applied
        cursor.execute("""
        SELECT * FROM applications
        WHERE student_id=%s AND job_id=%s
        """,(student_id,job_id))

        applied = cursor.fetchone()

        results.append({
            "id": job_id,
            "job": job[1],
            "score": score,
            "applied": applied
        })

    results = sorted(results,key=lambda x:x["score"],reverse=True)

    return render_template("job_suggestions.html",results=results)

#APPLY JOB
@app.route("/apply_job/<int:job_id>")
def apply_job(job_id):

    student_id = session["user_id"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    INSERT INTO applications(student_id,job_id)
    VALUES(%s,%s)
    """,(student_id,job_id))

    conn.commit()

    return redirect("/suggest_jobs")

@app.route('/viewapplication')
def viewapplication():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT users.name, jobs.title, applications.status
    FROM applications
    JOIN users ON applications.student_id = users.id
    JOIN jobs ON applications.job_id = jobs.id
    """)

    applications = cursor.fetchall()

    return render_template(
        'view_applicants.html',
        applications=applications
    )


#COMPANY VIEW APPLICANTS
@app.route("/view_applicants/<int:job_id>")
def view_applicants(job_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT users.id, users.name, users.email, applications.status
    FROM applications
    JOIN users ON applications.student_id = users.id
    WHERE applications.job_id=%s
    """,(job_id,))

    applicants = cursor.fetchall()

    return render_template("applicants.html", applicants=applicants, job_id=job_id)

@app.route("/update_status/<int:job_id>/<int:student_id>/<status>")
def update_status(job_id, student_id, status):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    UPDATE applications
    SET status=%s
    WHERE job_id=%s AND student_id=%s
    """,(status, job_id, student_id))

    conn.commit()

    return redirect(f"/view_applicants/{job_id}")

@app.route("/candidate/<int:student_id>")
def candidate(student_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT name, email FROM users WHERE id=%s
    """,(student_id,))

    user = cursor.fetchone()

    cursor.execute("""
    SELECT filename, skills FROM resumes
    WHERE student_id=%s ORDER BY id DESC LIMIT 1
    """,(student_id,))

    resume = cursor.fetchone()

    return render_template("candidate.html", user=user, resume=resume)

@app.route('/logout')
def logout():
    session.clear()
    return redirect('/')


if __name__=="__main__":
    app.run(debug=True)