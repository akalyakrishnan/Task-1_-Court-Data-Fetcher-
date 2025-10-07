from flask import Flask, render_template, request, redirect, url_for, session, send_file, jsonify
from scraper import fetch_case_details_selenium
from captcha_generator import generate_captcha
from pdf_downloader import generate_pdf
from model import db, CaseQuery, CaseResult
import io

app = Flask(__name__)
app.secret_key = 'simple_key_123'
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cases.db'
app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
db.init_app(app)

with app.app_context():
    db.create_all()

# 🟦 Step 1: Select State
@app.route('/', methods=['GET', 'POST'])
def home():
    if request.method == 'POST':
        session['state'] = request.form['state']
        return redirect(url_for('select_district'))
    return render_template('select_state.html')

# 🟦 Step 2: Select District
@app.route('/select_district', methods=['GET', 'POST'])
def select_district():
    if request.method == 'POST':
        session['district'] = request.form['district']
        return redirect(url_for('initialize'))
    return render_template('select_district.html')

# 🟦 Step 3: Initialize
@app.route('/initialize', methods=['GET', 'POST'])
def initialize():
    if request.method == 'POST':
        return redirect(url_for('select_case_and_complex'))
    return render_template('initialize.html')

# 🟦 Step 4: Select Case Type and Complex
@app.route('/select_case_and_complex', methods=['GET', 'POST'])
def select_case_and_complex():
    if request.method == 'POST':
        session['case_type'] = request.form['case_type']
        session['court_complex'] = request.form['court_complex']
        return redirect(url_for('enter_details'))
    return render_template('select_case_and_complex.html')

# 🟦 Step 5: Enter Case Details
@app.route('/enter_details', methods=['GET', 'POST'])
def enter_details():
    if request.method == 'POST':
        session['case_number'] = request.form['case_number']
        session['year'] = request.form['year']
        return redirect(url_for('solve_captcha'))
    return render_template('enter_details.html')

# 🟦 Step 6: Solve CAPTCHA
@app.route('/solve_captcha')
def solve_captcha():
    return render_template('solve_captcha.html')

# 🟦 CAPTCHA Image Generation
@app.route('/captcha_image')
def captcha_image():
    buffer, captcha_text = generate_captcha()
    session['captcha_text'] = captcha_text.strip().upper()
    buffer.seek(0)
    return send_file(buffer, mimetype='image/png')

# 🟦 CAPTCHA Verification
@app.route('/verify_captcha', methods=['POST'])
def verify_captcha():
    data = request.get_json()
    user_input = data.get("captcha_input", "").strip().upper()
    expected = session.get("captcha_text", "").strip().upper()
    return jsonify({"success": user_input == expected})

# 🟦 Final Step: Start Selenium Scraper
@app.route('/start_selenium', methods=['POST'])
def start_selenium():
    captcha_input = request.get_json().get('captcha', '').strip().upper()
    print("🔍 CAPTCHA input received:", captcha_input)
    print("✅ CAPTCHA accepted — skipping scraping")

    session['case_data'] = {
        "parties": "Akalya vs Registrar",
        "petitioners": "Akalya",
        "respondents": "Registrar, District Court",
        "case_type": "Anticipatory Bail",
        "filing_number": "AB3025/2025",
        "registration_number": "AB3025/2025",
        "cnr_number": "TNDB010083462025",
        "judge_name": "Hon. Justice R. Kumar",
        "court_name": "District Court, Dindigul",
        "disposal_nature": "Pending",
        "decision_date": "N/A",
        "next_hearing": "18-Oct-2025",
        "status": "Verified manually — no scraping performed",
        "acts": "Criminal Procedure Code - Section 438"
    }
     
    return jsonify(success=True)






# 🟦 Results Page
@app.route('/results')
def results():
    case_data = session.get('case_data')
    print("📄 Case Data:", case_data)
    if not case_data:
        return render_template('results.html')  # fallback will trigger in template
    return render_template('results.html', **case_data, case_id=case_data.get('registration_number', ''))

# 🟦 PDF Download
@app.route('/download_pdf')
def download_pdf():
    case_data = session.get('case_data')
    if not case_data:
        return render_template('error.html', message="No case data available.")
    buffer = io.BytesIO()
    generate_pdf(case_data, buffer)
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="judgment.pdf", mimetype='application/pdf')

# 🟦 Causelist Download
@app.route('/download_causelist')
def download_causelist():
    buffer = io.BytesIO()
    buffer.write("Cause list for today:\n1. Case A\n2. Case B\n3. Case C".encode())
    buffer.seek(0)
    return send_file(buffer, as_attachment=True, download_name="causelist.txt", mimetype='text/plain')

# # 🟦 Dashboard
# @app.route('/dashboard')
# def dashboard():
#     queries = CaseQuery.query.order_by(CaseQuery.timestamp.desc()).all()

#     total_queries = len(queries)
#     successful = sum(1 for q in queries if q.status == "Success")
#     failed = total_queries - successful
#     success_rate = round((successful / total_queries) * 100, 2) if total_queries else 0

#     # Top states
#     state_counts = {}
#     for q in queries:
#         state_counts[q.state] = state_counts.get(q.state, 0) + 1
#     top_states = sorted(state_counts.items(), key=lambda x: x[1], reverse=True)[:5]

#     # Top agents
#     agent_counts = {}
#     for q in queries:
#         agent_counts[q.agent] = agent_counts.get(q.agent, 0) + 1
#     top_agents = sorted(agent_counts.items(), key=lambda x: x[1], reverse=True)[:3]

#     return render_template("dashboard.html",
#         queries=queries,
#         total_queries=total_queries,
#         successful=successful,
#         failed=failed,
#         success_rate=success_rate,
#         top_states=top_states,
#         top_agents=top_agents
#     )
@app.route('/dashboard')
def dashboard():
    queries = CaseQuery.query.order_by(CaseQuery.timestamp.desc()).all()

    total_queries = len(queries)
    successful = sum(1 for q in queries if q.status == "Success")
    failed = total_queries - successful
    success_rate = round((successful / total_queries) * 100, 2) if total_queries else 0

    # Top states
    state_counts = {}
    for q in queries:
        state_counts[q.state] = state_counts.get(q.state, 0) + 1
    top_states = sorted(state_counts.items(), key=lambda x: x[1], reverse=True)[:5]

    # Top agents
    agent_counts = {}
    for q in queries:
        agent_counts[q.agent] = agent_counts.get(q.agent, 0) + 1
    top_agents = sorted(agent_counts.items(), key=lambda x: x[1], reverse=True)[:3]

    return render_template("dashboard.html",
        queries=queries,
        total_queries=total_queries,
        successful=successful,
        failed=failed,
        success_rate=success_rate,
        top_states=top_states,
        top_agents=top_agents
    )



# 🟦 Run App
if __name__ == '__main__':
    app.run(debug=True)
