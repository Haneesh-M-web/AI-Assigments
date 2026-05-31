# 🔧 MechBot — AI Automotive Expert (FREE)
Powered by **Groq Free API** or **Google Gemini API** — completely free, no credit card required for Groq.

---

## ✅ Quick Setup (3 steps)

### Step 1 — Get your FREE Groq API key
1. Go to 👉 https://console.groq.com/signup
2. Sign in or create a free Groq account
3. Copy the **GROQ_API_KEY** value

### Step 2 — Install dependencies
```bash
pip install flask requests
```

### Step 3 — Run MechBot
```bash
# Mac / Linux:
export GROQ_API_KEY=your_groq_api_key_here
python app.py

# Windows CMD:
set GROQ_API_KEY=your_groq_api_key_here
python app.py

# Windows PowerShell:
$env:GROQ_API_KEY="your_groq_api_key_here"
python app.py
```

If you prefer Gemini instead, set `GEMINI_API_KEY` and run the same command.

Then open your browser: **http://localhost:5000**

---

## 🚗 Features
- Vehicle diagnostics — symptoms, warning lights, OBD codes
- Step-by-step repair guides (brakes, engine, transmission, etc.)
- Maintenance schedules and service intervals
- All makes & models — cars, trucks, SUVs, EVs, motorcycles
- Cost estimates for common repairs
- Used car inspection checklists
- 12 quick-topic chips for common questions
- Sidebar with 10 vehicle system shortcuts

## 📁 Files
| File | Purpose |
|------|---------|
| `app.py` | Flask server + Gemini API integration |
| `index.html` | Full UI (served by Flask) |
| `requirements.txt` | Application dependencies |

## 🚀 Deploying MechBot

### Local deploy
1. Install dependencies:
```bash
pip install -r requirements.txt
```
2. Set your API key:
- Windows PowerShell:
```powershell
$env:GEMINI_API_KEY="your_gemini_api_key_here"
python app.py
```
- macOS/Linux:
```bash
export GEMINI_API_KEY=your_gemini_api_key_here
python app.py
```
3. Open browser: `http://localhost:5000`

### Docker deploy
```bash
docker build -t mechbot .
docker run -p 5000:5000 -e GEMINI_API_KEY=your_gemini_api_key_here mechbot
```

### Render deploy
This project is ready for Render with the included `render.yaml` and `Procfile`.

1. Push this repo to GitHub.
2. Create a new Web Service on Render.
3. Connect your GitHub repo and select the correct branch.
4. Set the environment variable:
   - `GEMINI_API_KEY`
5. Render will build using the `Dockerfile` or `Procfile` automatically.

### Cloud deploy
This project includes a `Procfile` and `Dockerfile` so it can run on services like Render, Railway, or Heroku.

## 💡 Gemini Free Tier Limits
- **15 requests/minute** — plenty for personal use
- **1 million tokens/day** — very generous
- No credit card required
- Model used: `gemini-2.0-flash` (fast & capable)