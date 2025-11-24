import streamlit as st
import cv2
import os
import datetime
import face_recognition
from db import create_tables, connect_db
from models import encode_face, load_encodings

os.makedirs("student_photos", exist_ok=True)
os.makedirs("face_encodings", exist_ok=True)

create_tables()

st.title("📚 Face Recognition Attendance System")
menu = st.sidebar.radio("Menu", ["Register Student", "Take Attendance", "Attendance Records"])

if menu == "Register Student":
    st.header("Register Student")
    name = st.text_input("Full Name")
    roll = st.text_input("Roll Number")
    photo = st.file_uploader("Upload JPG Image", type=["jpg", "jpeg"])

    if st.button("Register"):
        if name == "" or roll == "" or photo is None:
            st.error("Fill all fields")
        else:
            img_path = f"student_photos/{roll}.jpg"
            enc_path = f"face_encodings/{roll}.pkl"

            with open(img_path, "wb") as f:
                f.write(photo.read())

            if not encode_face(img_path, enc_path):
                st.error("No face detected")
            else:
                conn = connect_db()
                cur = conn.cursor()
                try:
                    cur.execute("INSERT INTO students(name, roll, photo_path, encoding_path) VALUES(?,?,?,?)",
                                (name, roll, img_path, enc_path))
                    conn.commit()
                    st.success("Registered successfully!")
                except:
                    st.error("Roll already exists!")
                conn.close()

elif menu == "Take Attendance":
    st.header("Take Attendance")
    if st.button("Capture"):
        cam = cv2.VideoCapture(0)
        ret, frame = cam.read()
        cam.release()

        if not ret:
            st.error("Camera error")
        else:
            st.image(frame, channels="BGR")

            encs, ids = load_encodings()
            small = cv2.resize(frame, (0,0), fx=0.5, fy=0.5)
            rgb = cv2.cvtColor(small, cv2.COLOR_BGR2RGB)
            faces = face_recognition.face_locations(rgb)

            if len(faces) == 0:
                st.error("No face found")
            else:
                face_enc = face_recognition.face_encodings(rgb)[0]
                matches = face_recognition.compare_faces(encs, face_enc)

                if True in matches:
                    idx = matches.index(True)
                    roll = ids[idx]

                    conn = connect_db()
                    cur = conn.cursor()
                    cur.execute("SELECT id,name FROM students WHERE roll=?", (roll,))
                    student = cur.fetchone()
                    date = datetime.date.today().isoformat()

                    cur.execute("INSERT INTO attendance(student_id,date,status) VALUES(?,?,?)",
                                (student[0], date, "Present"))
                    conn.commit()
                    conn.close()
                    st.success(f"Present marked for {student[1]} ({roll})")
                else:
                    st.warning("Face not matched")

elif menu == "Attendance Records":
    st.header("Attendance Records")
    conn = connect_db()
    data = conn.execute("""SELECT s.name,s.roll,a.date,a.status 
                            FROM attendance a 
                            JOIN students s ON s.id=a.student_id""").fetchall()
    conn.close()
    st.table(data)
