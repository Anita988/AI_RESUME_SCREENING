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


# LOGIN

@app.route("/",methods=["GET","POST"])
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

            if role=="company":
                return redirect("/company_dashboard")

            if role=="student":
                return redirect("/student_dashboard")
            
            if role=="admin":
                return redirect("/admin_dashboard")

    return render_template("login.html")


@app.route("/admin_dashboard")
def admin_dashboard():

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("SELECT * FROM users")
    users = cursor.fetchall()

    cursor.execute("""
    SELECT jobs.id, jobs.title, users.name
    FROM jobs
    JOIN users ON jobs.company_id = users.id
    """)
    jobs = cursor.fetchall()

    return render_template("admin_dashboard.html", users=users, jobs=jobs)
# REGISTER

@app.route("/register",methods=["GET","POST"])
def register():

    if request.method=="POST":

        name=request.form["name"]
        email=request.form["email"]
        password=request.form["password"]
        role=request.form["role"]

        conn=get_connection()
        cursor=conn.cursor()

        cursor.execute("""
        INSERT INTO users(name,email,password,role)
        VALUES(%s,%s,%s,%s)
        """,(name,email,password,role))

        conn.commit()

        return redirect("/")

    return render_template("login.html")


# COMPANY DASHBOARD

@app.route("/company_dashboard")
def company_dashboard():

    company_id = session["user_id"]

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("""
    SELECT id,title,description,skills
    FROM jobs
    WHERE company_id=%s
    """,(company_id,))

    jobs = cursor.fetchall()

    return render_template("company_dashboard.html",jobs=jobs)

@app.route("/delete_job/<int:job_id>")
def delete_job(job_id):

    conn = get_connection()
    cursor = conn.cursor()

    cursor.execute("DELETE FROM jobs WHERE id=%s",(job_id,))

    conn.commit()

    return redirect("/company_dashboard")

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

        return redirect("/company_dashboard")

    cursor.execute("SELECT title,description,skills FROM jobs WHERE id=%s",(job_id,))
    job = cursor.fetchone()

    return render_template("edit_job.html",job=job,job_id=job_id)


# ADD JOB

@app.route("/add_job", methods=["GET","POST"])
def add_job():

    if request.method == "POST":

        title = request.form["title"]
        description = request.form["description"]
        skills = request.form["skills"]

        company_id = session["user_id"]

        conn = get_connection()
        cursor = conn.cursor()

        cursor.execute("""
        INSERT INTO jobs(company_id,title,description,skills)
        VALUES(%s,%s,%s,%s)
        """,(company_id,title,description,skills))

        conn.commit()

        return redirect("/company_dashboard")

    return render_template("add_job.html")


# STUDENT DASHBOARD

@app.route("/student_dashboard")
def student_dashboard():

    return render_template("student_dashboard.html")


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

    # Get jobs with company name
    cursor.execute("""
    SELECT jobs.id, jobs.title, jobs.description, users.name
    FROM jobs
    JOIN users ON jobs.company_id = users.id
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
            "company": job[3],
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


if __name__=="__main__":
    app.run(debug=True)