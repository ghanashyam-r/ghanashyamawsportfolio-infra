# Ghanashyam R – Projects

## Ghanashyam's Cloud-Native AI Portfolio Platform
- **What it is:** Ghanashyam designed, built and deployed this AI portfolio platform himself. It is live at https://ghanashyamr.com.
- **Problem it solves:** recruiters can ask questions about his background and get answers grounded in his real documents, instead of reading a static resume.
- **Architecture:**
  - A Next.js + TypeScript static site on Amazon S3, served through Amazon CloudFront.
  - CloudFront routes /api/chat to an API Gateway HTTP API.
  - API Gateway invokes a Python AWS Lambda function.
  - The Lambda retrieves the 5 most relevant chunks from an Amazon Bedrock Knowledge Base, then generates an answer with Amazon Nova Micro.
  - The AWS infrastructure is defined in Terraform, except the Bedrock Knowledge Base, which was set up in the AWS console.
- **Ghanashyam's contribution:** sole developer. He did the architecture, infrastructure, backend, frontend, prompt design, deployment and troubleshooting.
- **Results:**
  - The site and chatbot are live.
  - Running cost is close to zero at portfolio traffic; the domain costs about $11 per year.
  - The RAG design evolved in three stages: no retrieval, then loading every document into each prompt, then managed vector search.
- **Status:** live. Planned next steps are conversation logging, an agent loop and CI/CD (see architecture.md).
- **Code:**
  - Frontend: https://github.com/ghanashyam-r/ghanashyamawsportfolio-frontend
  - Infrastructure and backend: https://github.com/ghanashyam-r/ghanashyamawsportfolio-infra

## Ghanashyam's CrimeCast machine learning project
- **What it is:** CrimeCast is a crime-category prediction model built on the Los Angeles crime dataset.
- **Approach:** exploratory data analysis, then a comparison of XGBoost, Random Forest and Logistic Regression.
- **Result:** XGBoost reached about 95.6% accuracy.
- **Context:** built on Kaggle as part of the IIT Madras Diploma in Data Science.
- **Technologies:** Python, scikit-learn, XGBoost, Pandas, NumPy.
- **Code:** https://github.com/ghanashyam-r/Machine-Learning-Project-CrimeForecast

## Ghanashyam's Library Management System
- **What it is:** a multi-user web application for managing e-books across sections of an online library.
- **How it works:** librarians manage sections and e-books, and users can search for books. Automated reminders run as background jobs.
- **Technologies:** Flask (backend), Vue.js (frontend), SQLite with SQLAlchemy, Redis and Celery for background tasks, Bootstrap.
- **Features:** role-based access, e-book management, search, automated reminders.
- **Code:** https://github.com/ghanashyam-r/LibraryManagement

## Ghanashyam's AWS Cloud Resume Challenge
- **What it is:** Ghanashyam completed the AWS Cloud Resume Challenge, a cloud-hosted resume website.
- **Technologies:** S3 and CloudFront for hosting; Lambda, API Gateway and DynamoDB for the backend; a CI/CD pipeline for deployment.

## Ghanashyam's Movie Recommendation System
Ghanashyam built a content-based movie recommendation system that suggests films using similarity algorithms.
- **Technologies:** Python, Flask, Pandas, NumPy.
- **Code:** https://github.com/ghanashyam-r/Movie-Recommendation-System

## Ghanashyam's Grocery Store web application
Ghanashyam built a Flask-based grocery store web application with multi-user authentication.
- **Code:** https://github.com/ghanashyam-r/grocerystore_flask
