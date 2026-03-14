# AI CRM HCP Interaction Module

## Project Overview

The **AI CRM HCP Interaction Module** is an AI-powered system designed to help pharmaceutical field representatives log and manage their interactions with healthcare professionals (HCPs) such as doctors.

Field representatives frequently meet doctors to discuss medications, treatment options, and product information. These interactions must be documented for tracking and analysis.

This application provides two methods to log interactions:

1. **Structured Interaction Form**
2. **AI-Powered Chat Interface**

The structured form allows users to manually enter interaction details, while the AI chat enables users to describe meetings in natural language. The AI system extracts key information and generates structured summaries.

All interaction data is stored in a PostgreSQL database for future reference.

---

# Features

### Structured Interaction Logging

Users can log interaction details using a structured form containing fields such as:

- HCP Name
- Date
- Time
- Interaction Type
- Topics Discussed
- Materials Shared
- Interest Level
- Outcome
- Notes

---

### AI-Powered Interaction Logging

Users can describe doctor meetings using natural language.

Example:

Met Dr Sharma at Apollo Clinic today. Discussed insulin therapy for type 2 diabetes patients. The doctor requested sample units.

The AI extracts important details and returns a structured summary including:

- Doctor Name
- Clinic Location
- Discussion Topic
- Interest Level
- Outcome
- Suggested Follow-up Actions

---

### LangGraph Agent Tools

The AI system uses LangGraph agents to perform various tasks through tools:

1. Log Interaction Tool – stores interaction details in database
2. Summarize Interaction Tool – generates structured meeting summaries
3. Suggest Follow-up Tool – recommends next steps after meetings
4. Retrieve Interaction History Tool – fetches previous doctor interactions
5. Update Interaction Tool – allows editing previously logged interactions

---

# Tech Stack

### Frontend

- React
- Redux
- HTML
- CSS
- JavaScript

### Backend

- Python
- FastAPI

### AI System

- LangGraph
- Groq LLM

### Database

- PostgreSQL

---

# Project Architecture

```
Frontend (React)
        |
        | HTTP API Requests
        |
Backend (FastAPI)
        |
        | AI Processing
        |
LangGraph Agent
        |
        | LLM Processing
        |
Groq LLM
        |
        | Data Storage
        |
PostgreSQL Database
```

---

# Project Folder Structure

```
ai-crm-hcp-module
│
├── backend
│   ├── main.py
│   ├── langgraph_agent.py
│   ├── database.py
│   ├── models.py
│   ├── agent.py
│   ├── schemas.py
│   ├── tools
│   ├── .env
│   └── venv
│
├── frontend
│   ├── src
│   ├── components
│   ├── redux
│   └── package.json
│
├── docker-compose.yml
└── README.md
```

---

# Installation Guide

## 1. Clone the Repository

```
git clone <repository-url>
cd ai-crm-hcp-module
```

---

# Backend Setup

### Navigate to Backend

```
cd backend
```

### Create Virtual Environment

```
python -m venv venv
```

### Activate Virtual Environment

Windows:

```
venv\Scripts\activate
```

Mac/Linux:

```
source venv/bin/activate
```

---

### Install Dependencies

```
pip install -r requirements.txt
```

---

### Configure Environment Variables

Create a `.env` file in the backend folder.

```
GROQ_API_KEY=your_groq_api_key
DATABASE_URL=your_postgres_connection
```

---

### Run Backend Server

```
uvicorn main:app --reload
```

Backend will run at:

```
http://127.0.0.1:8000
```

Swagger API docs:

```
http://127.0.0.1:8000/docs
```

---

# Frontend Setup

### Navigate to Frontend

```
cd frontend
```

---

### Install Dependencies

```
npm install
```

---

### Run Development Server

```
npm run dev
```

Frontend will run at:

```
http://localhost:5173
```

(or depending on configuration)

---

# API Endpoints

### Log Interaction

```
POST /log-interaction
```

Stores interaction data in database.

---

### AI Chat

```
POST /chat
```

Processes natural language interaction description using AI.

---

### Retrieve Interaction

```
GET /interactions
```

Fetches previously logged interaction records.

---

# Example AI Chat Input

```
Met Dr Sharma at Apollo Clinic today. Discussed insulin therapy for type 2 diabetes patients. The doctor showed strong interest and requested sample units.
```

### AI Output

Doctor Name: Dr Sharma
Clinic Location: Apollo Clinic
Discussion Topic: Insulin therapy
Interest Level: High
Outcome: Doctor requested sample units
Suggested Follow-up: Provide samples and schedule follow-up meeting

---

# Use Case

This system is useful for:

- Pharmaceutical Sales Teams
- Healthcare CRM Systems
- Medical Representative Tracking
- Interaction Documentation

It helps organizations maintain structured records of healthcare professional interactions and improves productivity through AI-assisted logging.

---

# What I Learned

Through this project, I learned:

- Building APIs using FastAPI
- Integrating AI systems using LangGraph
- Using LLMs to convert natural language into structured data
- Connecting AI systems with databases
- Designing AI-powered CRM applications

---

# Future Improvements

Possible enhancements for the system include:

- Dashboard analytics for interaction insights
- Doctor interaction history visualization
- Automated follow-up reminders
- Voice-to-text interaction logging
- Authentication and role-based access control

---

# Author

Developed as part of the AI CRM HCP Interaction Module assignment.
