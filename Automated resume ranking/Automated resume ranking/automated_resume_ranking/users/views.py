from django.conf import settings
from django.shortcuts import render, redirect
import pandas as pd
from .models import UserRegistrationModel
from django.contrib import messages


def UserRegisterActions(request):
    if request.method == 'POST':
        user = UserRegistrationModel(
            name=request.POST['name'],
            loginid=request.POST['loginid'],
            password=request.POST['password'],
            mobile=request.POST['mobile'],
            email=request.POST['email'],
            locality=request.POST['locality'],
            address=request.POST['address'],
            city=request.POST['city'],
            state=request.POST['state'],
            status='waiting'
        )
        user.save()
        messages.success(request,"Registration successful!")
    return render(request, 'UserRegistrations.html') 


def UserLoginCheck(request):
    if request.method == "POST":
        loginid = request.POST.get('loginid')
        pswd = request.POST.get('pswd')
        print("Login ID = ", loginid, ' Password = ', pswd)
        try:
            check = UserRegistrationModel.objects.get(loginid=loginid, password=pswd)
            status = check.status
            print('Status is = ', status)
            if status == "activated":
                request.session['id'] = check.id
                request.session['loggeduser'] = check.name
                request.session['loginid'] = loginid
                request.session['email'] = check.email
                data = {'loginid': loginid}
                print("User id At", check.id, status)
                return render(request, 'users/UserHomePage.html', {})
            else:
                messages.success(request, 'Your Account Not at activated')
                return render(request, 'UserLogin.html')
        except Exception as e:
            print('Exception is ', str(e))
            pass
        messages.success(request, 'Invalid Login id and password')
    return render(request, 'UserLogin.html', {})

def UserHome(request):
    return render(request, 'users/userbase.html', {})

def index(request):
    return render(request,"index.html")
import os
import re
import csv
import PyPDF2
import matplotlib.pyplot as plt
from rapidfuzz import process
from nltk.stem import WordNetLemmatizer
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from django.shortcuts import render

# Ensure folders exist
os.makedirs("static", exist_ok=True)
os.makedirs("media/resumes", exist_ok=True)

DEGREES_LIST = [
    "Bachelor of Technology", "B.Tech", "Master of Computer Applications", "MCA",
    "Bachelor of Science", "B.Sc", "Master of Science", "M.Sc", "Bachelor of Engineering", "BE", "ME", "M.Tech"
]

SKILLS_LIST = [
    "Python", "Java", "C++", "HTML", "CSS", "JavaScript", "React", "Node.js", "Django",
    "Flask", "SQL", "MongoDB", "Machine Learning", "Deep Learning", "AI", "Git", "Linux", "AWS"
]

SOFTWARE_JOB_TITLES = [
    "Software Engineer", "Developer", "Backend Developer", "Frontend Developer",
    "Full Stack Developer", "Python Developer", "Java Developer", "Web Developer",
    "Mobile Developer", "Django Developer", "Machine Learning Engineer",
    "Data Scientist", "AI Engineer", "Cloud Engineer", "DevOps Engineer"
]

# PDF text extraction using PyPDF2
def extract_text_from_pdf(pdf_path):
    text = ""
    with open(pdf_path, "rb") as file:
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            text += page.extract_text() or ""
    return text.strip()

# Load resumes from folder
def load_resumes_from_folder(folder_path):
    resume_texts = []
    for filename in os.listdir(folder_path):
        if filename.endswith(".pdf"):
            file_path = os.path.join(folder_path, filename)
            resume_texts.append((filename, extract_text_from_pdf(file_path)))
    return resume_texts

# Preprocess text
def preprocess_text(text):
    lemmatizer = WordNetLemmatizer()
    stop_words = set(stopwords.words("english"))
    tokens = word_tokenize(text.lower())
    return [
        lemmatizer.lemmatize(token)
        for token in tokens if token.isalpha() and token not in stop_words
    ]

# Fuzzy match keywords
def fuzzy_match_keywords(tokens, keywords, threshold=80):
    matches = []
    for token in tokens:
        match, score, _ = process.extractOne(token, keywords)
        if score >= threshold:
            matches.append(match)
    return list(set(matches))

# Extract info from resume
def extract_information_from_text(text):
    email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
    emails = re.findall(email_pattern, text)

    tokens = preprocess_text(text)
    degrees = fuzzy_match_keywords(tokens, DEGREES_LIST)
    skills = fuzzy_match_keywords(tokens, SKILLS_LIST)

    return {
        "Emails": emails,
        "Skills": skills,
        "Degree": degrees
    }

# Process all resumes
def process_resumes(folder_path):
    data = {}
    for filename, text in load_resumes_from_folder(folder_path):
        data[filename] = extract_information_from_text(text)
    return data

# Calculate similarity
def calculate_similarity(resume_info, job_desc):
    resume_text = " ".join(resume_info["Skills"] + resume_info["Degree"])
    corpus = [" ".join(preprocess_text(job_desc)), " ".join(preprocess_text(resume_text))]
    tfidf = TfidfVectorizer()
    matrix = tfidf.fit_transform(corpus)
    similarity = cosine_similarity(matrix[0:1], matrix[1:2])[0][0]
    return similarity

# Rank resumes
def rank_resumes(resumes_data, job_desc):
    ranked = []
    for filename, info in resumes_data.items():
        sim = calculate_similarity(info, job_desc)
        ranked.append((filename, info["Emails"], sim))
    return sorted(ranked, key=lambda x: x[2], reverse=True)

# Predict matches
def predict_resume_match(ranked_resumes, resumes_data, threshold=0.25):
    predictions = []
    for rank, (filename, emails, similarity) in enumerate(ranked_resumes, start=1):
        label = "Match" if similarity >= threshold else "No Match"
        email_list = ", ".join(emails) if emails else "N/A"
        skills = ", ".join(resumes_data[filename].get("Skills", []))
        degree = ", ".join(resumes_data[filename].get("Degree", []))

        predictions.append((rank, filename, email_list, skills, degree, round(similarity, 2), label))

    return predictions

# Save predictions to CSV
def save_predictions_to_csv(predictions, output_file="resume_predictions.csv"):
    with open(output_file, "w", newline="", encoding="utf-8") as csvfile:
        writer = csv.writer(csvfile)
        writer.writerow(["Rank", "Resume", "Emails", "Skills", "Degree", "Similarity", "Prediction"])
        for row in predictions:
            writer.writerow(row)

# Django view
def upload_view(request):
    if request.method == 'POST':
        job_desc = request.POST.get('job_description', "").strip()

        # Check for software-related job title
        if not any(title.lower() in job_desc.lower() for title in SOFTWARE_JOB_TITLES):
            return render(request, 'users/upload.html', {
                'error': "Only software-related job descriptions are supported. Processing skipped."
            })

        resume_files = request.FILES.getlist('resumes')
        folder = 'media/resumes'

        for f in resume_files:
            file_path = os.path.join(folder, f.name)
            with open(file_path, 'wb+') as destination:
                for chunk in f.chunks():
                    destination.write(chunk)

        resumes_data = process_resumes(folder)
        ranked_resumes = rank_resumes(resumes_data, job_desc)
        predictions = predict_resume_match(ranked_resumes, resumes_data)
        save_predictions_to_csv(predictions)

        return render(request, 'users/results.html', {
            'predictions': predictions,
        })

    return render(request, 'users/upload.html')
