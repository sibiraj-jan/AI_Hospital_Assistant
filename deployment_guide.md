# Deployment Guide - MediCore AI

Guide for deploying **MediCore AI** to local machines and production environments (Docker, Gunicorn, Nginx, Railway, and Render).

---

## 1. Local Development Quickstart

1. **Clone the Repository**:
   ```bash
   git clone https://github.com/your-username/MediCore_AI.git
   cd MediCore_AI
   ```

2. **Setup Virtual Environment**:
   ```bash
   python -m venv venv
   source venv/Scripts/activate  # On Windows
   # source venv/bin/activate    # On Linux/macOS
   ```

3. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

4. **Train AI Classifier Model**:
   ```bash
   python app/ai_models/train_models.py
   ```
   *(This outputs the trained model `disease_model.joblib` inside the `app/ai_models` directory)*

5. **Run Seed / Test Server**:
   ```bash
   python run.py
   ```
   *The site will be live at `http://localhost:5000`*

---

## 2. Docker Container Deployment

Create a `Dockerfile` in the root directory:

```dockerfile
# Use official slim Python runtime
FROM python:3.10-slim

# Set environment paths
WORKDIR /app
ENV FLASK_ENV=production
ENV PORT=8000

# Install dependencies
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

# Copy source tree
COPY . .

# Run scikit-learn training script to compile model binary
RUN python app/ai_models/train_models.py

# Expose target port
EXPOSE 8000

# Start production web server
CMD ["gunicorn", "--bind", "0.0.0.0:8000", "run:app"]
```

Build and run the container locally:
```bash
docker build -t medicore-ai .
docker run -p 8000:8000 --env SECRET_KEY=your_key_here medicore-ai
```

---

## 3. Production Deployments (Render / Railway)

### Environment Configurations
Set the following environment variables in your deployment dashboard:

| Variable | Description | Example / Default |
|---|---|---|
| `FLASK_ENV` | Mode state | `production` |
| `SECRET_KEY` | Flask cryptography | *Random long hash* |
| `DATABASE_URL` | MySQL/PostgreSQL connection string | `mysql+pymysql://user:pass@host:port/db` |
| `GEMINI_API_KEY` | Google Gemini AI | *Your Gemini API Key* |
| `OPENWEATHER_API_KEY` | Climate Advisory alerts | *Your OpenWeather Key* |
| `TWILIO_ACCOUNT_SID` | SMS notifications | *Your Twilio SID* |
| `TWILIO_AUTH_TOKEN` | SMS auth | *Your Twilio Auth Token* |
| `TWILIO_PHONE_NUMBER` | SMS sender | *Your Twilio Number* |
| `MAIL_USERNAME` | Gmail SMTP sender account | `services@gmail.com` |
| `MAIL_PASSWORD` | Gmail App Password | *Your Google App Password* |

### Deploying to Render
1. Create a new **Web Service** on Render.
2. Link your Git repository.
3. Configure settings:
   - **Environment**: `Python`
   - **Build Command**: `pip install -r requirements.txt && python app/ai_models/train_models.py`
   - **Start Command**: `gunicorn -b 0.0.0.0:$PORT run:app`
4. Click **Deploy Web Service**.

### Deploying to Railway
1. Start a new Project on Railway.
2. Add a **MySQL** database service.
3. Add a **GitHub repo** service and link it.
4. Railway will auto-detect the Python requirements and start command. Ensure the **Build Command** runs the training script:
   - Build Command: `pip install -r requirements.txt && python app/ai_models/train_models.py`
5. Bind the MySQL connection string:
   - Copy the MySQL URL variable as `DATABASE_URL` in the Python application settings.
6. Deploy.

---

## 4. Nginx Reverse Proxy Setup

When deploying to a dedicated Linux server (e.g. AWS EC2, DigitalOcean), bind Gunicorn to `localhost:8000` and use Nginx as a reverse proxy:

```nginx
server {
    listen 80;
    server_name yourdomain.com;

    location / {
        proxy_pass http://127.0.0.1:8000;
        proxy_set_header Host $host;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }

    location /static/ {
        alias /app/app/static/;
        expires 30d;
        add_header Cache-Control "public, no-transform";
    }
}
```
