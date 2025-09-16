import os
import re
import zipfile
import tempfile
from flask import Flask, render_template, request, send_file
from PyPDF2 import PdfReader

app = Flask(__name__)

@app.route("/")
def index():
    return render_template("index.html")

@app.route("/upload", methods=["POST"])
def upload_files():
    uploaded_files = request.files.getlist("files")
    if not uploaded_files:
        return "⚠️ No files uploaded"

    # Create a temp dir that WON'T auto-delete
    tmpdir = tempfile.mkdtemp()
    renamed_files = []

    for uploaded_file in uploaded_files:
        filepath = os.path.join(tmpdir, uploaded_file.filename)
        uploaded_file.save(filepath)

        reader = PdfReader(filepath)
        text = ""
        for page in reader.pages:
            text += page.extract_text() or ""

        text = " ".join(text.split())

        if "This participation certificate" in text:
            name = text.split("This participation certificate")[0].strip()
            safe_name = re.sub(r'[\\/*?:"<>|]', "", name)
            new_filename = f"{safe_name}.pdf"
            new_filepath = os.path.join(tmpdir, new_filename)

            counter = 1
            while os.path.exists(new_filepath):
                new_filename = f"{safe_name} ({counter}).pdf"
                new_filepath = os.path.join(tmpdir, new_filename)
                counter += 1

            os.rename(filepath, new_filepath)
            renamed_files.append(new_filepath)

    # ✅ Save ZIP in current working directory, NOT inside tmpdir
    zip_path = os.path.join(os.getcwd(), "renamed_certificates.zip")
    with zipfile.ZipFile(zip_path, "w") as zipf:
        for file in renamed_files:
            zipf.write(file, os.path.basename(file))

    return send_file(zip_path, as_attachment=True)

if __name__ == "__main__":
    app.run(debug=True)
