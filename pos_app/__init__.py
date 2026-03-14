from flask import Flask
from pos_app.utils import format_price
import os

def create_app():
    app = Flask(__name__)
    app.secret_key = os.environ.get('SECRET_KEY', 'super_secret_key_for_pos_app')
    
    # Register Template Filters
    app.add_template_filter(format_price)
    
    # Register Blueprints
    from pos_app.routes.auth import auth_bp
    from pos_app.routes.admin import admin_bp
    from pos_app.routes.reports import reports_bp
    from pos_app.routes.pos import pos_bp
    
    app.register_blueprint(auth_bp)
    app.register_blueprint(admin_bp)
    app.register_blueprint(reports_bp)
    app.register_blueprint(pos_bp)
    
    # Serve PWA files from root
    from flask import send_from_directory

    @app.route('/sw.js')
    def service_worker():
        return send_from_directory(os.path.join(app.root_path, 'static'), 'sw.js')

    @app.route('/manifest.json')
    def manifest():
        return send_from_directory(os.path.join(app.root_path, 'static'), 'manifest.json')
    
    return app
