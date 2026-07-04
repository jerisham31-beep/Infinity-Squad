"""
AI Placement Prediction & Career Guidance Platform
Flask application entry point.
"""
import io
import os
from datetime import timedelta

from flask import (
    Flask, render_template, request, redirect, url_for,
    session, flash, jsonify, send_file,
)
from werkzeug.utils import secure_filename

from config import Config
from utils.db import execute_query, get_db_connection
from utils.db_init import init_database
from utils.decorators import login_required, admin_required
from utils.validators import allowed_file
from services.auth_service import register_user, authenticate_user
from services.stats_service import (
    get_home_stats, get_admin_stats, calculate_profile_completion,
)
from services.prediction_service import calculate_placement_chances
from services.ml_service import train_model, get_model_accuracy
from services.dataset_service import (
    process_upload, log_upload, export_dataset, delete_dataset,
    replace_dataset, get_missing_values_summary, get_dataset_quality,
)
from services.stats_service import get_dataset_stats
from services.resume_service import analyze_resume, get_latest_analysis
from services.career_service import get_career_recommendations
from services.company_service import get_company_eligibility
from services.recommendation_service import get_improvement_recommendations, get_chart_data


def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.permanent_session_lifetime = Config.PERMANENT_SESSION_LIFETIME

    os.makedirs(Config.UPLOAD_DATASET_FOLDER, exist_ok=True)
    os.makedirs(Config.UPLOAD_RESUME_FOLDER, exist_ok=True)

    with app.app_context():
        try:
            init_database()
        except Exception as exc:
            print("Database init warning:", exc)

    # ---------------- AUTH ----------------
    @app.route('/')
    def index():
        if 'username' in session:
            return redirect(url_for('home'))
        return render_template('signup.html')

    @app.route('/signup', methods=['POST'])
    def signup():
        success, errors = register_user(
            request.form.get('fullname', ''),
            request.form.get('email', ''),
            request.form.get('username', ''),
            request.form.get('password', ''),
            request.form.get('confirm_password', ''),
        )
        if success:
            flash("Registration successful! Please login.", "success")
            return redirect(url_for('login_page'))
        for err in errors:
            flash(err, "danger")
        return redirect(url_for('index'))

    @app.route('/login', methods=['GET', 'POST'])
    def login_page():
        if request.method == 'POST':
            user, error = authenticate_user(
                request.form.get('username', ''),
                request.form.get('email', ''),
                request.form.get('password', ''),
            )
            if user:
                session.permanent = True
                session['username'] = user['username']
                session['fullname'] = user['fullname']
                session['role'] = user.get('role', 'student')
                flash(f"Welcome back, {user['fullname']}!", "success")
                if session['role'] == 'admin':
                    return redirect(url_for('admin_dashboard'))
                return redirect(url_for('home'))
            flash(error, "danger")
        return render_template('login.html')

    @app.route('/logout')
    def logout():
        session.clear()
        flash("You have been logged out.", "info")
        return redirect(url_for('login_page'))

    # ---------------- HOME ----------------
    @app.route('/home')
    @login_required
    def home():
        accuracy = get_model_accuracy()
        stats = get_home_stats(accuracy)
        return render_template('home.html', fullname=session.get('fullname'), stats=stats)

    # ---------------- PROFILE ----------------
    def _get_profile(username):
        return execute_query(
            "SELECT * FROM student_profile WHERE username = %s",
            (username,), fetch_one=True,
        )

    @app.route('/profile')
    @login_required
    def profile():
        profile_data = _get_profile(session['username'])
        return render_template('profile.html', profile=profile_data, username=session['username'])

    @app.route('/save_profile', methods=['POST'])
    @login_required
    def save_profile():
        username = session['username']
        fields = {
            'fullname': request.form.get('fullname'),
            'reg_no': request.form.get('reg_no'),
            'department': request.form.get('department'),
            'year_of_study': request.form.get('year_of_study'),
            'cgpa': request.form.get('cgpa'),
            'tenth_percentage': request.form.get('tenth_percentage'),
            'twelfth_percentage': request.form.get('twelfth_percentage'),
            'semester_gpa': request.form.get('semester_gpa') or request.form.get('cgpa'),
            'backlogs': request.form.get('backlogs', 0),
            'programming_skills': request.form.get('programming_skills'),
            'technical_skills': request.form.get('technical_skills'),
            'soft_skills': request.form.get('soft_skills'),
            'programming_score': request.form.get('programming_score') or 0,
            'technical_skill_score': request.form.get('technical_skill_score') or 0,
            'communication_score': request.form.get('communication_score') or 0,
            'aptitude_score': request.form.get('aptitude_score') or 0,
            'logical_reasoning': request.form.get('logical_reasoning') or 0,
            'certifications': request.form.get('certifications'),
            'internships': request.form.get('internships'),
            'projects': request.form.get('projects'),
            'hackathons': request.form.get('hackathons'),
            'leadership_score': request.form.get('leadership_score') or 0,
            'attendance': request.form.get('attendance') or 85,
            'github_url': request.form.get('github_url'),
            'linkedin_url': request.form.get('linkedin_url'),
        }

        resume_file = request.files.get('resume')
        if resume_file and resume_file.filename:
            if allowed_file(resume_file.filename, Config.ALLOWED_RESUME_EXTENSIONS):
                fname = secure_filename(f"{username}_{resume_file.filename}")
                rpath = os.path.join(Config.UPLOAD_RESUME_FOLDER, fname)
                resume_file.save(rpath)
                fields['resume_path'] = rpath
                analysis = analyze_resume(rpath, username)
                fields['resume_score'] = analysis.get('resume_score', 0)
            else:
                flash("Resume must be PDF or DOCX.", "warning")

        completion = calculate_profile_completion({**fields, 'username': username})
        fields['profile_completion'] = completion

        existing = execute_query(
            "SELECT id FROM student_profile WHERE username = %s",
            (username,), fetch_one=True,
        )

        try:
            if existing:
                execute_query(
                    """
                    UPDATE student_profile SET
                        fullname=%s, reg_no=%s, department=%s, year_of_study=%s,
                        cgpa=%s, tenth_percentage=%s, twelfth_percentage=%s,
                        semester_gpa=%s, backlogs=%s, programming_skills=%s,
                        technical_skills=%s, soft_skills=%s, programming_score=%s,
                        technical_skill_score=%s, communication_score=%s,
                        aptitude_score=%s, logical_reasoning=%s, certifications=%s,
                        internships=%s, projects=%s, hackathons=%s,
                        leadership_score=%s, attendance=%s, github_url=%s,
                        linkedin_url=%s, profile_completion=%s,
                        resume_score=COALESCE(%s, resume_score),
                        resume_path=COALESCE(%s, resume_path)
                    WHERE username=%s
                    """,
                    (
                        fields['fullname'], fields['reg_no'], fields['department'],
                        fields['year_of_study'], fields['cgpa'], fields['tenth_percentage'],
                        fields['twelfth_percentage'], fields['semester_gpa'], fields['backlogs'],
                        fields['programming_skills'], fields['technical_skills'], fields['soft_skills'],
                        fields['programming_score'], fields['technical_skill_score'],
                        fields['communication_score'], fields['aptitude_score'],
                        fields['logical_reasoning'], fields['certifications'],
                        fields['internships'], fields['projects'], fields['hackathons'],
                        fields['leadership_score'], fields['attendance'],
                        fields['github_url'], fields['linkedin_url'], completion,
                        fields.get('resume_score'), fields.get('resume_path'), username,
                    ),
                    commit=True,
                )
            else:
                execute_query(
                    """
                    INSERT INTO student_profile (
                        username, fullname, reg_no, department, year_of_study,
                        cgpa, tenth_percentage, twelfth_percentage, semester_gpa, backlogs,
                        programming_skills, technical_skills, soft_skills,
                        programming_score, technical_skill_score, communication_score,
                        aptitude_score, logical_reasoning, certifications, internships,
                        projects, hackathons, leadership_score, attendance,
                        github_url, linkedin_url, profile_completion, resume_score, resume_path
                    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s,%s)
                    """,
                    (
                        username, fields['fullname'], fields['reg_no'], fields['department'],
                        fields['year_of_study'], fields['cgpa'], fields['tenth_percentage'],
                        fields['twelfth_percentage'], fields['semester_gpa'], fields['backlogs'],
                        fields['programming_skills'], fields['technical_skills'], fields['soft_skills'],
                        fields['programming_score'], fields['technical_skill_score'],
                        fields['communication_score'], fields['aptitude_score'],
                        fields['logical_reasoning'], fields['certifications'],
                        fields['internships'], fields['projects'], fields['hackathons'],
                        fields['leadership_score'], fields['attendance'],
                        fields['github_url'], fields['linkedin_url'], completion,
                        fields.get('resume_score', 0), fields.get('resume_path'),
                    ),
                    commit=True,
                )
            flash(f"Profile updated successfully! Completion: {completion}%", "success")
            return redirect(url_for('profile'))
        except Exception as exc:
            print("Save profile error:", exc)
            flash("Failed to save profile. Please check your details.", "danger")
            return redirect(url_for('profile'))

    # ---------------- PREDICT ----------------
    @app.route('/predict')
    @login_required
    def predict():
        profile_data = _get_profile(session['username'])
        if not profile_data:
            flash("Please complete your student profile before predicting.", "warning")
            return redirect(url_for('profile'))
        prediction = calculate_placement_chances(profile_data)
        return render_template('predict.html', prediction=prediction, profile=profile_data)

    # ---------------- IMPROVEMENT DASHBOARD ----------------
    @app.route('/improvement')
    @login_required
    def improvement():
        profile_data = _get_profile(session['username'])
        recommendations, progress = get_improvement_recommendations(profile_data)
        return render_template(
            'improvement.html',
            recommendations=recommendations,
            progress=progress,
            profile=profile_data,
        )

    @app.route('/api/charts/data')
    @login_required
    def api_chart_data():
        profile_data = _get_profile(session['username'])
        return jsonify(get_chart_data(profile_data))

    # ---------------- RESUME ----------------
    @app.route('/resume')
    @login_required
    def resume_page():
        analysis = None
        latest = get_latest_analysis(session['username'])
        if latest:
            analysis = {
                'resume_score': latest.get('resume_score', 0),
                'ats_score': latest.get('ats_score', 0),
                'technical_score': latest.get('technical_score', 0),
                'communication_score': latest.get('communication_score', 0),
                'professional_score': latest.get('professional_score', 0),
                'missing_keywords': (latest.get('missing_keywords') or '').split(', '),
                'missing_sections': [],
                'suggestions': (latest.get('suggestions') or '').split(' | '),
                'sections_found': {},
            }
        profile_data = _get_profile(session['username'])
        if profile_data and profile_data.get('resume_path') and not analysis:
            if os.path.exists(profile_data['resume_path']):
                analysis = analyze_resume(profile_data['resume_path'], session['username'])
        return render_template('resume.html', analysis=analysis)

    @app.route('/resume/upload', methods=['POST'])
    @login_required
    def upload_resume():
        resume_file = request.files.get('resume')
        if not resume_file or not resume_file.filename:
            flash("Please select a resume file.", "warning")
            return redirect(url_for('resume_page'))
        if not allowed_file(resume_file.filename, Config.ALLOWED_RESUME_EXTENSIONS):
            flash("Only PDF and DOCX files allowed.", "danger")
            return redirect(url_for('resume_page'))
        fname = secure_filename(f"{session['username']}_{resume_file.filename}")
        rpath = os.path.join(Config.UPLOAD_RESUME_FOLDER, fname)
        resume_file.save(rpath)
        analysis = analyze_resume(rpath, session['username'])
        execute_query(
            "UPDATE student_profile SET resume_path=%s, resume_score=%s WHERE username=%s",
            (rpath, analysis.get('resume_score', 0), session['username']),
            commit=True,
        )
        flash(f"Resume analyzed! Score: {analysis.get('resume_score', 0)}", "success")
        return render_template('resume.html', analysis=analysis)

    # ---------------- CAREER & COMPANIES ----------------
    @app.route('/career')
    @login_required
    def career_page():
        profile_data = _get_profile(session['username'])
        careers = get_career_recommendations(profile_data)
        return render_template('career.html', careers=careers)

    @app.route('/companies')
    @login_required
    def companies_page():
        profile_data = _get_profile(session['username'])
        companies = get_company_eligibility(profile_data)
        return render_template('companies.html', companies=companies)

    # ---------------- EXPLORE (Career AI Chat) ----------------
    @app.route('/explore')
    @login_required
    def explore():
        profile_data = _get_profile(session['username'])
        return render_template('explore.html', profile=profile_data)

    @app.route('/chat', methods=['POST'])
    @login_required
    def chat():
        username = session['username']
        data = request.json or {}
        user_msg = data.get("message", "").strip().lower()
        profile = _get_profile(username)

        if not profile:
            return jsonify({"response": "Please complete your student profile first for personalized guidance."})

        dept = profile.get('department') or 'your department'
        cgpa = float(profile.get('cgpa') or 0.0)
        skills = profile.get('programming_skills') or ''
        tech = profile.get('technical_skills') or ''
        backlogs = int(profile.get('backlogs') or 0)

        if any(w in user_msg for w in ["hello", "hi", "hey", "greetings"]):
            response = f"Hello {profile['fullname']}! I am your CareerAI Counselor. Based on your profile ({dept}, CGPA: {cgpa}), how can I guide you today?"
        elif any(w in user_msg for w in ["web", "frontend", "backend", "fullstack", "javascript"]):
            response = f"Web Development is highly relevant for {dept} graduates. "
            if any(s in skills.lower() for s in ["javascript", "html", "css", "react"]):
                response += "You already have web skills! Build a full-stack project with React + Node.js."
            else:
                response += "Start with HTML/CSS/JS, then React and Node.js. Add projects to GitHub!"
        elif any(w in user_msg for w in ["ai", "ml", "machine learning", "data science", "python"]):
            response = "For AI & Data Science: master Python, SQL, Pandas, Scikit-Learn, and TensorFlow. "
            response += f"Your CGPA of {cgpa} {'makes you competitive' if cgpa >= 7.5 else 'can be offset with strong projects on Kaggle/GitHub'}."
        elif any(w in user_msg for w in ["resume", "portfolio", "cv"]):
            response = f"Resume tips: 1 page, highlight projects, list skills ({skills}), add certifications, host code on GitHub."
        elif "backlog" in user_msg:
            response = f"You have {backlogs} backlog(s). Most product companies require 0 active backlogs." if backlogs > 0 else "Zero backlogs — major advantage for screening!"
        elif any(w in user_msg for w in ["interview", "prepare", "cracking"]):
            response = "Cover: Aptitude, DSA, CS Fundamentals (DBMS, OS, OOP), and Projects. Check Resources tab!"
        elif any(w in user_msg for w in ["salary", "package", "lpa"]):
            response = "Typical packages: Mass recruiters 3.6-4.5 LPA, Mid-tier 6-12 LPA, Top product 15-30+ LPA."
        else:
            response = f"Based on your {dept} profile, focus on building portfolio and daily coding practice. What domain interests you?"

        return jsonify({"response": response})

    # ---------------- RESOURCES ----------------
    @app.route('/resources')
    @login_required
    def resources():
        return render_template('resources.html')

    # ---------------- ADMIN ----------------
    @app.route('/admin/dashboard')
    @admin_required
    def admin_dashboard():
        accuracy = get_model_accuracy()
        stats = get_admin_stats(accuracy)
        return render_template('admin/dashboard.html', stats=stats)

    @app.route('/admin/dataset')
    @admin_required
    def admin_dataset():
        stats = get_dataset_stats()
        missing = get_missing_values_summary()
        quality = get_dataset_quality()
        return render_template(
            'admin/dataset.html',
            stats=stats,
            missing_values=missing,
            quality=quality,
            upload_result=session.pop('upload_result', None),
            train_result=session.pop('train_result', None),
        )

    @app.route('/admin/dataset/upload', methods=['POST'])
    @admin_required
    def admin_dataset_upload():
        result = process_upload(request.files.get('dataset'), session['username'])
        if result.get('success'):
            train_result = train_model()
            session['upload_result'] = result
            session['train_result'] = train_result
            log_upload(result, train_result.get('accuracy', 0) if train_result.get('success') else 0)
            if train_result.get('success'):
                flash(f"Dataset imported! Model accuracy: {train_result['accuracy']}%", "success")
            else:
                flash(f"Dataset imported but training failed: {train_result.get('message')}", "warning")
        else:
            for err in result.get('errors', ['Upload failed']):
                flash(err, "danger")
        return redirect(url_for('admin_dataset'))

    @app.route('/admin/dataset/replace', methods=['POST'])
    @admin_required
    def admin_dataset_replace():
        result = replace_dataset(request.files.get('dataset'), session['username'])
        if result.get('success'):
            train_result = train_model()
            session['upload_result'] = result
            session['train_result'] = train_result
            log_upload(result, train_result.get('accuracy', 0) if train_result.get('success') else 0)
            flash("Dataset replaced and model retrained.", "success")
        else:
            for err in result.get('errors', ['Replace failed']):
                flash(err, "danger")
        return redirect(url_for('admin_dataset'))

    @app.route('/admin/dataset/retrain', methods=['POST'])
    @admin_required
    def admin_dataset_retrain():
        result = train_model()
        if result.get('success'):
            flash(f"Model retrained! Accuracy: {result['accuracy']}%", "success")
        else:
            flash(result.get('message', 'Training failed'), "danger")
        return redirect(url_for('admin_dataset'))

    @app.route('/admin/dataset/delete', methods=['POST'])
    @admin_required
    def admin_dataset_delete():
        delete_dataset()
        flash("Dataset and model deleted.", "info")
        return redirect(url_for('admin_dataset'))

    @app.route('/admin/dataset/download/<format_type>')
    @admin_required
    def admin_dataset_download(format_type):
        df = export_dataset(format_type)
        if df is None or df.empty:
            flash("No dataset to download.", "warning")
            return redirect(url_for('admin_dataset'))
        if format_type == 'xlsx':
            output = io.BytesIO()
            df.to_excel(output, index=False, engine='openpyxl')
            output.seek(0)
            return send_file(output, mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
                             as_attachment=True, download_name='placement_dataset.xlsx')
        output = io.StringIO()
        df.to_csv(output, index=False)
        output.seek(0)
        return send_file(
            io.BytesIO(output.getvalue().encode()),
            mimetype='text/csv',
            as_attachment=True,
            download_name='placement_dataset.csv',
        )

    return app


app = create_app()

if __name__ == "__main__":
    app.run(debug=True)
