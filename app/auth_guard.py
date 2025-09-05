PUBLIC_PATHS = {'/login','/ingresar','/healthz','/me','/debug/login'}
from flask import Blueprint, request, session, redirect, url_for
guard_bp = Blueprint('guard_bp', __name__)
@guard_bp.before_app_request
def _auth_guard():
    path = request.path or '/'
    if path.startswith('/static'):
        return
    if path in ('/login','/logout'):
        return
    if session.get('user') or session.get('username'):
        return
    return redirect(url_for('login'))


from flask import current_app as app
@app.before_request
def _enforce_single_session():
    r = _auth_guard()
    if r is not None:
        return r
