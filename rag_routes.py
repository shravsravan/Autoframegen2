import os
import zipfile
from flask import Blueprint, request, jsonify, render_template, current_app, send_file
from .rag_pipeline import RagPipeline
from .utils import save_uploaded_file, ocr_image_to_text, allowed_file

rag_bp = Blueprint('rag', __name__)
_pipeline = RagPipeline()

UPLOAD_DIR = os.environ.get('RAG_UPLOAD_DIR', 'rag/uploads')
GENERATED_DIR = os.path.join("rag", "generated")
os.makedirs(GENERATED_DIR, exist_ok=True)


@rag_bp.route('/')
def home():
    return render_template('index.html')


@rag_bp.route('/query', methods=['POST'])
def query():
    try:
        question = ""
        # multipart (supports image upload)
        if request.content_type and 'multipart/form-data' in request.content_type:
            question = request.form.get('question', '') or ''

            # Optional image → OCR → index text into RAG
            if 'image' in request.files and request.files['image']:
                img = request.files['image']
                if not allowed_file(img.filename):
                    return jsonify({'success': False, 'error': 'file type not allowed'}), 400

                saved = save_uploaded_file(img, UPLOAD_DIR)
                try:
                    ocr_text = ocr_image_to_text(saved)
                    if ocr_text and ocr_text.strip():
                        _pipeline.add_document(ocr_text)
                except Exception as e:
                    # Don’t fail the whole request if OCR isn’t installed or errors out
                    current_app.logger.exception("OCR failed; continuing without OCR: %s", e)

        else:
            body = request.get_json() or {}
            question = body.get('question', '') or ''

        if not question:
            question = "Summarize the indexed content"

        result = _pipeline.answer(question)

        # Normal text response from RAG
        if isinstance(result, str):
            return jsonify({'success': True, 'answer': result})

        # Framework generation (files + tree) from pipeline
        if isinstance(result, dict) and "files" in result:
            zip_path = create_zip_from_files(result["files"])
            return jsonify({
                'success': True,
                'answer': "Framework generated successfully.",
                'tree': result.get("tree", ""),
                'download': "/rag/download/" + os.path.basename(zip_path)
            })

        # Fallback (unexpected type)
        return jsonify({'success': False, 'error': 'Unexpected response from pipeline'}), 500

    except Exception as e:
        current_app.logger.exception(e)
        return jsonify({'success': False, 'error': str(e)}), 500


@rag_bp.route('/download/<filename>', methods=['GET'])
def download(filename):
    file_path = os.path.join(GENERATED_DIR, filename)
    if not os.path.exists(file_path):
        return jsonify({'error': 'File not found'}), 404
    return send_file(file_path, as_attachment=True)


def create_zip_from_files(files_dict):
    """
    files_dict = {
        "src/main/java/com/yourcompany/framework/base/BaseTest.java": "...",
        "src/test/java/com/yourcompany/framework/stepdefs/GoogleSearchSteps.java": "..."
    }
    """
    # Ensure deterministic-ish name without overwriting
    existing = [f for f in os.listdir(GENERATED_DIR) if f.endswith('.zip')]
    zip_name = f"framework_{len(existing)+1}.zip"
    zip_path = os.path.join(GENERATED_DIR, zip_name)

    with zipfile.ZipFile(zip_path, 'w', compression=zipfile.ZIP_DEFLATED) as zf:
        for path, content in files_dict.items():
            # Ensure forward slashes inside zip
            arcname = path.replace("\\", "/")
            zf.writestr(arcname, content)

    return zip_path
