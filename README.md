### 🖥️ Core AI Engine Status Dashboard

Welcome to the **Virtual Try-On AI Operations Workspace**. Use this live panel checkpoint to monitor operational microservices, engine configurations, and deployment pipelines.

#### 🚦 Service Gateways & Targets
* **API Framework Base:** `http://localhost:5000`
* **Static Media Ingress Paths:** `/uploads` | `/outputs` | `/catalogue`
* **Core Image Infrastructure Engine:** `gemini-3.1-flash-image`
* **Motion Interpolation Pipeline:** `veo-3.1-fast-generate-preview`

---

### 🛠️ Active Development Checkpoints

| Phase | Pipeline Event | Command / Tool Hook | Status |
| :--- | :--- | :--- | :--- |
| **01** | Dependency Verification | `pip install -r requirements.txt` | 🟢 Ready |
| **02** | Catalogue Initialization | `python generate_catalogue_images.py` | 🟢 Ready |
| **03** | Interface Execution | `python app.py` | 🟢 Active |
| **04** | Security Boundary Configuration | Checked via `.gitignore` filters | 🔒 Shielded |

---

### ⚡ Quick Diagnostic & Testing Actions
Run these short validation checks inside the workspace terminal to isolate running bugs instantly:

* **API Microservice Health Verification:**
    ```bash
    curl -X GET http://localhost:5000/api/health
    ```
* **Local Secret Configuration Verification:**
    ```bash
    grep "GEMINI_API_KEY" .env
    ```
* **Check Cached Output Media Quantities:**
    ```bash
    ls -l outputs/ | wc -l
    ```

---

### ⚠️ Operational Runbook & System Triggers
1. **Model Token Limit Overages (`429` Responses):** The dashboard will pass through a `RESOURCE_EXHAUSTED` string flag to the client. Pause manual testing actions for approximately 60 seconds to reset rate window caps.
2. **AVIF Decoding Protection:** Enforced at the base of `app.py`. Do not alter the order of top-level structural imports; removing `pillow_avif` early-loading steps will break support for direct uploads from mobile devices.
