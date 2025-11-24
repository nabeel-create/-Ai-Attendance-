import face_recognition
import pickle
import os

def encode_face(image_path, encoding_path):
    img = face_recognition.load_image_file(image_path)
    faces = face_recognition.face_locations(img)
    if len(faces) == 0:
        return False
    encoding = face_recognition.face_encodings(img)[0]
    with open(encoding_path, "wb") as f:
        pickle.dump(encoding, f)
    return True

def load_encodings(folder="face_encodings"):
    encodings, info = [], []
    for file in os.listdir(folder):
        if file.endswith(".pkl"):
            with open(f"{folder}/{file}", "rb") as f:
                encodings.append(pickle.load(f))
            info.append(file.replace(".pkl", ""))
    return encodings, info
