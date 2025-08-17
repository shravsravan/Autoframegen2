import os
import json
import zipfile
import tempfile
from io import BytesIO
from flask import render_template, request, jsonify, send_file, session
from app import app
from framework_generator import FrameworkGenerator

@app.route('/')
def index():
    """Main page with framework selection interface"""
    return render_template('index.html')

@app.route('/generate_preview', methods=['POST'])
def generate_preview():
    """Generate project structure preview based on user selections"""
    try:
        data = request.get_json()
        app.logger.info(f"Received data: {data}")
        
        if not data:
            raise ValueError("No data received in request")
            
        # Store selections in session for later use
        session['framework_selections'] = data
        
        app.logger.info("Creating FrameworkGenerator...")
        generator = FrameworkGenerator(data)
        
        app.logger.info("Generating structure preview...")
        structure = generator.generate_structure_preview()
        
        # Get language-specific information
        language = data.get('language', 'python')
        app.logger.info(f"Getting frameworks for language: {language}")
        framework_info = generator.get_frameworks_for_language(language)
        
        app.logger.info("Getting project summary...")
        summary = generator.get_project_summary()
        
        result = {
            'success': True,
            'structure': structure,
            'summary': summary,
            'language': language,
            'available_frameworks': framework_info
        }
        
        app.logger.info("Preview generated successfully")
        return jsonify(result)
        
    except Exception as e:
        app.logger.error(f"Error generating preview: {str(e)}")
        app.logger.exception("Full traceback:")
        return jsonify({'success': False, 'error': str(e)}), 500



@app.route('/download_project')
def download_project():
    """Generate and download the complete project as a ZIP file"""
    try:
        if 'framework_selections' not in session:
            return "No project configuration found. Please generate a project first.", 400
        
        selections = session['framework_selections']
        generator = FrameworkGenerator(selections)
        
        # Create in-memory ZIP file
        zip_buffer = BytesIO()
        
        with zipfile.ZipFile(zip_buffer, 'w', zipfile.ZIP_DEFLATED) as zip_file:
            # Generate all project files
            project_files = generator.generate_complete_project()
            
            for file_path, content in project_files.items():
                zip_file.writestr(file_path, content)
        
        zip_buffer.seek(0)
        
        # Generate project name based on selections
        project_name = generator.get_project_name()
        
        return send_file(
            zip_buffer,
            as_attachment=True,
            download_name=f"{project_name}.zip",
            mimetype='application/zip'
        )
        
    except Exception as e:
        app.logger.error(f"Error generating download: {str(e)}")
        return f"Error generating project: {str(e)}", 500


