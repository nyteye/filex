from reportlab.lib.pagesizes import A4
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm

summary = r"""
Project: Gemini Chatbot (University Project)

Overview:
- Small chatbot web app using Flask backend and Google Gemini model.
- Frontend: HTML/CSS/JavaScript, Chat UI with JSON viewer.
- Backend: Flask routes that call Gemini and persist conversations to data.json.

Location:
C:\Users\visha\Music\New folderx\chatbot-app

How it works:
- User types message in UI -> frontend sends POST /api/chat
- Flask (app.py) forwards to Gemini API and returns assistant reply
- Each exchange is saved to data.json with timestamp and token estimate

Key Files:
- app.py: Flask server, routes, Gemini integration, save/load JSON
- requirements.txt: dependencies (Flask, google-generativeai, python-dotenv, protobuf)
- templates/index.html: UI layout
- static/style.css: styling and background
- static/script.js: frontend logic and JSON viewer
- static/*: background images added to project
- data.json: persistent chat history
- .env: contains GEMINI_API_KEY (not in git)

Routes:
- GET / : serves UI
- POST /api/chat : send user message, get assistant reply
- GET /api/chat-history : return data.json
- DELETE /api/chat-history : clear history
- GET /api/stats : returns basic stats

Data.json structure example:
{
  "conversations": [
    {
      "timestamp": "2025-12-05T12:34:56Z",
      "user": "Hello",
      "assistant": "Hi — how can I help?",
      "tokens": 10
    }
  ]
}

How to run locally (PowerShell):
1. python -m venv .venv
2. .\.venv\Scripts\Activate.ps1
3. pip install -r requirements.txt
4. set GEMINI_API_KEY in .env
5. python app.py
6. Open http://127.0.0.1:5000

Notes & Next Steps:
- Keep .env secret
- For production, use a real DB and auth
- Optional improvements: per-user history, conversation context, SQLite migration

"""

def create_pdf(output_path='project_summary.pdf'):
    doc = SimpleDocTemplate(output_path, pagesize=A4,
                            rightMargin=20*mm, leftMargin=20*mm,
                            topMargin=20*mm, bottomMargin=20*mm)
    styles = getSampleStyleSheet()
    normal = styles['Normal']
    heading = styles['Heading1']

    flow = []
    flow.append(Paragraph('Gemini Chatbot — Project Summary', heading))
    flow.append(Spacer(1, 6*mm))

    for line in summary.split('\n'):
        if line.strip() == '':
            flow.append(Spacer(1, 3*mm))
        else:
            flow.append(Paragraph(line.replace('    ', '&nbsp;&nbsp;&nbsp;&nbsp;'), normal))
            flow.append(Spacer(1, 1*mm))

    doc.build(flow)
    print(f'PDF written to {output_path}')

if __name__ == '__main__':
    create_pdf()
