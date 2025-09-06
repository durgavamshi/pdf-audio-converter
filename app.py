from flask import Flask, request, redirect, url_for, send_file, render_template, flash
from werkzeug.utils import secure_filename
import PyPDF2
from gtts import gTTS
import os

app = Flask(__name__)
app.config['UPLOAD_FOLDER'] = 'uploads'
app.config['AUDIO_FOLDER'] = 'audio'
app.secret_key = 'supersecretkey'

# Ensure the folders exist
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
os.makedirs(app.config['AUDIO_FOLDER'], exist_ok=True)

def extract_text_from_pdf(pdf_path):
    try:
        with open(pdf_path, 'rb') as file:
            reader = PyPDF2.PdfReader(file)
            text = ''
            for page_num in range(len(reader.pages)):
                page_text = reader.pages[page_num].extract_text()
                if page_text:
                    text += page_text
            print("Extracted Text from PDF:\n", text)  # Print extracted text to the terminal
            return text if text else None
    except Exception as e:
        print(f"Error extracting text from PDF: {e}")
        return None

def convert_text_to_audio(text, audio_path, lang='en'):
    try:
        tts = gTTS(text=text, lang=lang)
        tts.save(audio_path)
        print(f"Audio file saved as {audio_path}")
    except Exception as e:
        print(f"Error converting text to audio: {e}")

@app.route('/', methods=['GET', 'POST'])
def upload_file():
    if request.method == 'POST':
        if 'file' not in request.files:
            flash('No file part')
            return redirect(request.url)
        file = request.files['file']
        if file.filename == '':
            flash('No selected file')
            return redirect(request.url)
        if file and file.filename.endswith('.pdf'):
            filename = secure_filename(file.filename)
            pdf_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
            file.save(pdf_path)
            
            text = extract_text_from_pdf(pdf_path)
            if text:
                audio_filename = filename.rsplit('.', 1)[0] + '.mp3'
                audio_path = os.path.join(app.config['AUDIO_FOLDER'], audio_filename)
                convert_text_to_audio(text, audio_path)
                audio_download_link = url_for('download_file', filename=audio_filename)
                return render_template('upload.html', audio_download_link=audio_download_link)
            else:
                flash('Failed to extract text from PDF')
        else:
            flash('Invalid file type. Please upload a PDF file.')
    return render_template('upload.html')

@app.route('/download/<filename>')
def download_file(filename):
    return send_file(os.path.join(app.config['AUDIO_FOLDER'], filename))

if __name__ == "__main__":
    app.run(debug=True)