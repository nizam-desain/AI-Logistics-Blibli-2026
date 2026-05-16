# 🚀 Blibli Agentic AI Control Tower
**AI Open Innovation Challenge 2026 - Team President Consulting**

Agentic Control Tower is an enterprise-grade, event-driven logistics intelligence platform designed to transition operations from reactive monitoring to proactive, AI-driven decision making.

## 🧠 The 3 AI Agents
1. **Predictive SLA Agent (XGBoost):** Proactively predicts delivery delays using historical and real-time environmental telematics.
2. **Vision Agent (YOLOv8):** Validates physical hub congestion and bottlenecks via real-time CCTV analysis.
3. **Carbon Agent (GLEC v3):** Dynamically optimizes alternative routes to balance speed and strict ESG carbon emission standards.

## 🏗️ Architecture & Tech Stack
* **Microservices Backend:** Python, Flask, Flask-SocketIO (Zero-latency Event Streaming)
* **ML Inference Layer:** Joblib (Decoupled training & inference for sub-millisecond execution)
* **Persistence Layer:** SQLite (Embedded audit trail & logging)
* **Frontend SPA:** HTML5, CSS3, JS, Leaflet.js (Geospatial), Chart.js (Executive BI)

## ⚙️ How to Run the Simulation
This project includes an IoT Simulator to demonstrate real-time event ingestion. Follow these steps in separate terminal windows:

**Step 1: Install Dependencies**
`pip install -r requirements.txt`

**Step 2: Compile the AI Model (Model Registry)**
`python train_model.py` 
*(This reads the historical CSV and exports the `xgboost_model_v1.pkl` inference engine)*

**Step 3: Boot the Enterprise Event Bus & API**
`python ai_server.py`
*(Server runs on port 5000 with active WebSocket and SQLite DB)*

**Step 4: Launch the Dispatcher UI**
Open `index.html` in your browser (e.g., via Live Server on port 8080).

**Step 5: Inject Live Telemetry (Start Simulation)**
`python iot_simulator.py`
*(Watch the map and alert logs populate dynamically via Server-Sent Events!)*