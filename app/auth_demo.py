from flask import Blueprint, request, session, redirect, url_for, render_template
auth_bp = Blueprint('auth_bp', __name__)

@auth_bp.route('/login', methods=['GET','POST'])
def login():
    if request.method == 'POST':
        u = (request.form.get('username') or '').strip()
        p = (request.form.get('password') or '').strip()
        if u == 'demo' and p == 'judexia':
            session['user'] = u
            return redirect(url_for('index')) if 'index' in globals() else redirect('/')
        return render_template('auth/login.html', error='Usuario o contraseña incorrectos.')
    return render_template('auth/login.html')

@auth_bp.route('/logout')
def logout():
    session.pop('user', None)
    session.pop('username', None)
    return redirect(url_for('auth_bp.login'))
