from flask import Flask, render_template, request, jsonify, redirect, url_for, session
from models import db, User, ChatLog
from auth import generate_token, verify_token
from chatbot import generate_prompt, get_response, redact_input
from config import Config
from flask_httpauth import HTTPBasicAuth  # pip install flask-httpauth if needed, but using basic for login

app = Flask(__name__)
app.config.from_object(Config)
db.init_app(app)

# Create DB
with app.app_context():
    db.create_all()
    # Sample user (change in prod!)
    if not User.query.filter_by(username='admin').first():
        admin = User(username='admin', role='admin')
        admin.set_password('password123')
        db.session.add(admin)
        db.session.commit()

auth = HTTPBasicAuth()

@auth.verify_password
def verify_password(username, password):
    user = User.query.filter_by(username=username).first()
    if user and user.check_password(password):
        session['user_id'] = user.id
        session['role'] = user.role
        return username

@app.route('/')
def index():
    if 'user_id' not in session:
        return redirect(url_for('login'))
    return render_template('index.html')

@app.route('/login', methods=['GET', 'POST'])
def login():
    if request.method == 'POST':
        username = request.form['username']
        password = request.form['password']
        user = User.query.filter_by(username=username).first()
        if user and user.check_password(password):
            token = generate_token(user.id, user.role)
            session['token'] = token
            session['user_id'] = user.id
            session['role'] = user.role
            return redirect(url_for('index'))
    return '''
        <form method="post">
            Username: <input type="text" name="username"><br>
            Password: <input type="password" name="password"><br>
            <input type="submit" value="Login">
        </form>
    '''

@app.route('/chat', methods=['POST'])
@verify_token  # Requires JWT in headers for API calls
def chat():
    user_message = request.json.get('message')
    if not user_message:
        return jsonify({'error': 'No message'}), 400
    
    role = request.current_user['role']
    prompt = generate_prompt(user_message, role)
    ai_response = get_response(prompt)
    
    # Log to DB (audit)
    with app.app_context():
        log = ChatLog(user_id=request.current_user['user_id'], 
                      message=redact_input(user_message), 
                      response=ai_response)
        db.session.add(log)
        db.session.commit()
    
    return jsonify({'response': ai_response})

@app.route('/audit_logs')
@verify_token
def audit_logs():
    with app.app_context():
        logs = ChatLog.query.filter_by(user_id=request.current_user['user_id']).all()
        return jsonify([{'message': l.message, 'response': l.response, 'time': l.timestamp} for l in logs])

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)