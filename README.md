# ✈️ WanderlustAI – AI Travel Planner Agent

> **Powered by IBM Watsonx.ai · Granite Model · Flask · Bootstrap 5**

A full-featured, AI-powered travel planning web application built with Python Flask and IBM Watsonx.ai. The intelligent agent uses IBM's Granite language model to generate personalized itineraries, estimate budgets, recommend destinations, and provide expert travel advice.

---

## 🌟 Features

| Feature | Description |
|---|---|
| 🤖 **AI Chat Interface** | Real-time conversational travel planning with IBM Granite |
| 🗺️ **Itinerary Planner** | Day-by-day AI-generated travel itineraries |
| 🧭 **Destination Explorer** | Comprehensive travel guides for any destination |
| 💰 **Budget Calculator** | AI-powered travel cost estimation and breakdowns |
| 👥 **Travel Profile** | Personalized preferences for family/group/solo trips |
| 🌤️ **Weather Advice** | Season-based travel advice and climate information |
| 🧳 **Packing Lists** | Custom packing lists by destination and activity |
| 🌙 **Dark Mode** | Full dark/light theme with localStorage persistence |
| 📱 **Mobile Responsive** | Optimized for all screen sizes |
| ⚙️ **AGENT_INSTRUCTIONS** | Fully customizable agent behavior in `app.py` |

---

## 🏗️ Project Structure

```
travel-planner/
├── app.py                    # Flask backend + Watsonx.ai integration
├── requirements.txt          # Python dependencies
├── .env.example              # Environment variable template
├── .env                      # Your credentials (never commit this!)
├── templates/
│   └── index.html            # Main HTML template (single-page app)
└── static/
    ├── css/
    │   └── style.css         # All styles with CSS variables
    └── js/
        └── app.js            # Frontend logic and API calls
```

---

## 🚀 Quick Start

### Prerequisites

- Python 3.10 or higher
- An [IBM Cloud account](https://cloud.ibm.com/registration)
- An IBM Watsonx.ai project

### Step 1 — Clone / Download

```bash
# If using git
git clone <your-repo-url>
cd travel-planner
```

### Step 2 — Create Virtual Environment

```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install Dependencies

```bash
pip install -r requirements.txt
```

### Step 4 — Configure Environment Variables

```bash
# Copy the example file
cp .env.example .env   # macOS/Linux
copy .env.example .env  # Windows
```

Open `.env` and fill in your credentials:

```env
IBM_API_KEY=your_ibm_cloud_api_key_here
IBM_PROJECT_ID=your_watsonx_project_id_here
IBM_URL=https://us-south.ml.cloud.ibm.com
WATSONX_MODEL_ID=ibm/granite-3-8b-instruct
FLASK_SECRET_KEY=change-this-to-a-random-secret-key
FLASK_DEBUG=false
PORT=5000
```

### Step 5 — Run the Application

```bash
python app.py
```

Open your browser at **http://localhost:5000** 🎉

---

## 🔑 Getting IBM Watsonx.ai Credentials

### IBM Cloud API Key
1. Log in to [IBM Cloud Console](https://cloud.ibm.com)
2. Navigate to **Manage → Access (IAM) → API keys**
3. Click **Create an IBM Cloud API key**
4. Copy the key (shown only once!) and paste into `.env`

### Watsonx.ai Project ID
1. Go to [IBM watsonx.ai](https://dataplatform.cloud.ibm.com/)
2. Click **Projects** in the top navigation
3. Open your project (create one if needed: **New project → Create an empty project**)
4. Go to **Manage → General** tab
5. Copy the **Project ID** and paste into `.env`

### IBM URL
Use the URL matching your IBM Cloud region:
| Region | URL |
|---|---|
| US South (Dallas) | `https://us-south.ml.cloud.ibm.com` |
| EU (Frankfurt) | `https://eu-de.ml.cloud.ibm.com` |
| UK (London) | `https://eu-gb.ml.cloud.ibm.com` |
| AP (Tokyo) | `https://jp-tok.ml.cloud.ibm.com` |

---

## ⚙️ Customizing the Agent

Open `app.py` and find the `AGENT_INSTRUCTIONS` section (clearly marked). You can customize:

```python
AGENT_INSTRUCTIONS = """
You are "WanderlustAI"...

PERSONALITY & TONE:
- ...change to match your desired style

TRAVEL SPECIALIZATION:
- ...add or remove specializations

SAFETY RULES:
- ...add custom safety guidelines

DESTINATION PREFERENCES:
- ...set preferred destination styles

RECOMMENDATION STYLE:
- ...customize output format
"""
```

**Examples of customizations:**
- Change the agent name from `WanderlustAI` to your brand name
- Restrict to specific regions (e.g., "focus only on European destinations")
- Add specific disclaimer text for travel safety
- Change recommendation style (more concise, more detailed, etc.)
- Add specialized expertise (e.g., "expert in adventure travel and extreme sports")

---

## 🎮 Using the Application

### AI Chat
- Navigate to **AI Chat** from the navbar
- Fill in your **Travel Profile** on the right panel for personalized responses
- Use **Quick Suggestions** buttons to start quickly
- Press `Enter` to send, `Shift+Enter` for new lines
- Export your chat with the download button

### Itinerary Planner
- Go to **Itinerary** in the navbar
- Fill in destination, duration, travelers, budget, and interests
- Click **Generate Itinerary** for a complete day-by-day AI travel plan
- Use **Refine in Chat** to ask follow-up questions

### Destination Explorer
- Go to **Explorer** in the navbar
- Select what aspects to explore (attractions, food, culture, etc.)
- Get **Weather Advice** and **Packing Lists** directly
- Click any trending destination on the Dashboard to auto-explore

### Budget Calculator
- Go to **Budget** in the navbar
- Set destination, duration, travelers, and travel style
- Check which expense categories to include
- Get a detailed AI-powered cost breakdown

### Travel Profile
- Go to **Profile** in the navbar
- Set your traveler type, interests, dietary preferences, and more
- Save the profile — it persists between sessions (localStorage)
- All AI features will use your profile for personalization

---

## 🌐 API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| `GET` | `/` | Main application UI |
| `POST` | `/api/chat` | AI chat with travel context |
| `POST` | `/api/generate-itinerary` | Full itinerary generation |
| `POST` | `/api/budget-estimate` | Budget cost estimation |
| `POST` | `/api/destination-explorer` | Destination travel guide |
| `POST` | `/api/packing-list` | Packing list generation |
| `POST` | `/api/weather-advice` | Weather and climate advice |
| `GET` | `/api/health` | Health check / status |

### Example API Call

```bash
curl -X POST http://localhost:5000/api/chat \
  -H "Content-Type: application/json" \
  -d '{
    "message": "Plan a 5-day trip to Kyoto for 2 people on a $2000 budget",
    "history": [],
    "profile": {"traveler_type": "couple", "interests": "culture, food, temples"}
  }'
```

---

## 🚢 Deployment

### Deploying to IBM Cloud (Code Engine)

1. **Build Docker image:**
```dockerfile
# Create Dockerfile
FROM python:3.11-slim
WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY . .
EXPOSE 5000
CMD ["python", "app.py"]
```

2. **Build and push:**
```bash
docker build -t wanderlust-ai .
docker tag wanderlust-ai icr.io/<namespace>/wanderlust-ai:latest
docker push icr.io/<namespace>/wanderlust-ai:latest
```

3. **Deploy to Code Engine** via the IBM Cloud console, setting environment variables from your `.env`.

### Deploying to Heroku

```bash
pip install gunicorn
echo "web: gunicorn app:app" > Procfile
heroku create your-wanderlust-app
heroku config:set IBM_API_KEY=... IBM_PROJECT_ID=... IBM_URL=... FLASK_SECRET_KEY=...
git push heroku main
```

### Deploying to Railway / Render / Fly.io

Set the following environment variables in the platform dashboard:
- `IBM_API_KEY`
- `IBM_PROJECT_ID`
- `IBM_URL`
- `WATSONX_MODEL_ID`
- `FLASK_SECRET_KEY`

Start command: `python app.py` or `gunicorn app:app`

---

## 🛡️ Security Best Practices

- **Never commit `.env`** — add it to `.gitignore`
- Use a strong, random `FLASK_SECRET_KEY` in production
- Set `FLASK_DEBUG=false` in production
- Consider rate limiting with `flask-limiter` for public deployments
- Use HTTPS in production (handled by Heroku/Render/Cloud platforms automatically)

### .gitignore (add this)
```
.env
__pycache__/
*.pyc
venv/
.venv/
*.egg-info/
dist/
build/
```

---

## 🛠️ Troubleshooting

| Problem | Solution |
|---|---|
| `IBM_API_KEY must be set` | Copy `.env.example` to `.env` and fill in credentials |
| `401 Unauthorized` | Check your IBM API Key is valid and not expired |
| `404 Project not found` | Verify `IBM_PROJECT_ID` matches your Watsonx.ai project |
| `ModuleNotFoundError` | Run `pip install -r requirements.txt` in your virtualenv |
| `Port already in use` | Change `PORT=5001` in `.env` or kill the process using port 5000 |
| Empty AI responses | Ensure the Granite model is available in your region |

---

## 📦 Available Granite Models

| Model ID | Description |
|---|---|
| `ibm/granite-3-8b-instruct` | **Recommended** — Fast, capable, instruction-tuned |
| `ibm/granite-3-2b-instruct` | Lighter, faster responses |
| `ibm/granite-13b-chat-v2` | Larger, more detailed responses |
| `ibm/granite-13b-instruct-v2` | Instruction-tuned, comprehensive |

Change the model in `.env`:
```env
WATSONX_MODEL_ID=ibm/granite-13b-chat-v2
```

---

## 🤝 Contributing

1. Fork the repository
2. Create a feature branch: `git checkout -b feature/my-feature`
3. Make your changes and test thoroughly
4. Submit a pull request with a clear description

---

## 📄 License

MIT License — free to use, modify, and distribute.

---

## 🙏 Acknowledgments

- **IBM Watsonx.ai** — AI platform and Granite model hosting
- **IBM Granite** — Foundation language model
- **Flask** — Python web framework
- **Bootstrap 5** — Responsive UI components
- **Font Awesome** — Icons

---

*Built with ❤️ using IBM Watsonx.ai and Granite AI Models*
