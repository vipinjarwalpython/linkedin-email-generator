# Quick Start Guide

## 1. Setup (One-time)

```bash
# Create and activate virtual environment
python -m venv venv
venv\Scripts\activate   # Windows
# OR
source venv/bin/activate   # Mac/Linux

# Install dependencies
pip install -r requirements.txt

# Run setup script (creates folders + .env)
python setup.py
```

## 2. Run the Script

**Groq version (FREE & Fast):**
```bash
python linkedin_scraper_groq.py
```

**OpenAI version (Paid):**
```bash
python linkedin_scraper.py
```

## 3. Enter Profile URL

```
Enter LinkedIn profile URL: https://www.linkedin.com/in/username/
```

## 4. Check Results

**Outputs:** `outputs/ProfileName_timestamp.json`  
**Logs:** `logs/linkedin_scraper_timestamp.log`

---

## Get API Keys

**Groq (FREE):** https://console.groq.com/  
**OpenAI:** https://platform.openai.com/

---

## Example Output

```json
{
  "name": "John Doe",
  "title": "Software Engineer @ Google",
  "company": "Google",
  "about": "Passionate about AI...",
  "email": {
    "subject": "Impressed by Your AI Work",
    "body": "Hi John, I came across..."
  }
}
```

---

## Troubleshooting

**ChromeDriver error?**
- Delete: `C:\Users\Python\.wdm\drivers\chromedriver`
- Run again

**LinkedIn verification?**
- Complete verification in browser
- Press Enter in terminal

**API quota error?**
- Use Groq (free) instead of OpenAI
- Or add credits at https://platform.openai.com/account/billing

---

## Folder Structure

```
linkedin-email-generator/
├── outputs/           # JSON results
├── logs/             # Execution logs
├── venv/             # Virtual environment
└── .env              # Your credentials
```