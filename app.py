from flask import Flask, request, render_template
import psycopg2
import os
from datetime import datetime

app = Flask(__name__)
UPLOAD_FOLDER = 'uploads'
os.makedirs(UPLOAD_FOLDER, exist_ok=True)

# PostgreSQL connection
conn = psycopg2.connect(
    host="localhost",
    database="pacs_db",
    user="pacs_user",
    password="kebal"
)
cur = conn.cursor()

@app.route('/upload-scan', methods=['GET', 'POST'])
def upload_scan():
    message = ""
    if request.method == 'POST':
        try:
            name = request.form['name']
            gender = request.form['gender']
            dob = request.form['date_of_birth']
            complaint = request.form['complaint']
            scan_type = request.form['scan_type']
            file = request.files['file']

            # save file
            timestamp = datetime.now().strftime('%Y%m%d%H%M%S')
            filename = f"{timestamp}_{file.filename}"
            filepath = os.path.join(UPLOAD_FOLDER, filename)
            file.save(filepath)

            # check if patient exists
            cur.execute("SELECT patient_id FROM patients WHERE name=%s AND date_of_birth=%s", (name, dob))
            result = cur.fetchone()
            if result:
                patient_id = result[0]
            else:
                cur.execute(
                    "INSERT INTO patients(name, gender, date_of_birth) VALUES(%s,%s,%s) RETURNING patient_id",
                    (name, gender, dob)
                )
                patient_id = cur.fetchone()[0]
                conn.commit()

            # insert scan
            cur.execute(
                "INSERT INTO scans(patient_id, complaint, scan_type, file_url) VALUES(%s,%s,%s,%s)",
                (patient_id, complaint, scan_type, filepath)
            )
            conn.commit()

            message = f"Upload successful! File saved at: {filepath}"
        except Exception as e:
            message = f"Error: {str(e)}"

    return render_template('index.html', message=message)

if __name__ == '__main__':
    app.run(host='0.0.0.0', port=5000, debug=True)

