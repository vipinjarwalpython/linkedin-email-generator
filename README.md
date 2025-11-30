# LinkedIn Profile Scraper & Email Generator

Automate LinkedIn profile scraping and generate personalized emails using AI. This tool extracts profile information (name, title, company, about section) and creates professional, personalized emails using either OpenAI or Groq API.

## Features

- Automated LinkedIn login and profile scraping
- Extracts: Name, Title, Company, About section
- AI-powered personalized email generation
- Two AI options: OpenAI (paid) or Groq (free)
- Comprehensive logging system
- Organized output structure (logs/ and outputs/ folders)
- Files saved with profile names for easy identification
- JSON output with timestamps
- Error handling and retry logic

## Prerequisites

- Python 3.8 or higher
- Google Chrome browser
- LinkedIn account
- OpenAI API key OR Groq API key (Groq is free!)

## Project Structure

```
linkedin-email-generator/
├── venv/                          # Virtual environment
├── logs/                          # Log files (auto-created)
├── outputs/                       # JSON output files (auto-created)
├── linkedin_scraper.py            # Main script (OpenAI version)
├── linkedin_scraper_groq.py       # Main script (Groq version - FREE)
├── requirements.txt               # Dependencies
├── .env                           # Environment variables (create this)
├── .gitignore                     # Git ignore rules
└── chromedriver.exe              # Optional: Manual ChromeDriver
```

## Installation

### Quick Setup (Recommended)

```bash
# 1. Navigate to project folder
cd linkedin-email-generator

# 2. Create virtual environment
python -m venv venv

# 3. Activate virtual environment
# Windows:
venv\Scripts\activate
# Mac/Linux:
source venv/bin/activate

# 4. Install dependencies
pip install -r requirements.txt

# 5. Run setup script (creates folders and .env file)
python setup.py
```

### Manual Setup

**Step 1: Clone or Download Project**

```bash
mkdir linkedin-email-generator
cd linkedin-email-generator
```

**Step 2: Create Virtual Environment**

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**Mac/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

**Step 3: Install Dependencies**

**For OpenAI version (paid):**
```bash
pip install selenium==4.16.0 webdriver-manager==4.0.1 openai==1.54.0 python-dotenv==1.0.0 httpx==0.27.0
```

**For Groq version (FREE - recommended):**
```bash
pip install selenium==4.16.0 webdriver-manager==4.0.1 groq==0.4.1 python-dotenv==1.0.0
```

Or use requirements file:
```bash
pip install -r requirements.txt
```

**Step 4: Create Folders**
```bash
mkdir logs
mkdir outputs
```

**Step 5: Setup Environment Variables**

**Step 5: Setup Environment Variables**

Create a `.env` file in the project root:

**For OpenAI:**
```env
OPENAI_API_KEY=sk-proj-your_openai_api_key_here
LINKEDIN_EMAIL=your_linkedin_email@example.com
LINKEDIN_PASSWORD=your_linkedin_password
```

**For Groq (FREE):**
```env
GROQ_API_KEY=gsk_your_groq_api_key_here
LINKEDIN_EMAIL=your_linkedin_email@example.com
LINKEDIN_PASSWORD=your_linkedin_password
```

### Step 6: Get API Keys

#### Option A: OpenAI (Paid - $5 minimum)
1. Visit: https://platform.openai.com/
2. Sign up and add billing information
3. Go to: https://platform.openai.com/api-keys
4. Create new API key
5. Copy and paste into `.env` file

#### Option B: Groq (FREE - Recommended)
1. Visit: https://console.groq.com/
2. Sign up (no credit card required)
3. Go to API Keys section
4. Click "Create API Key"
5. Copy the key (starts with `gsk_`)
6. Paste into `.env` file

## Usage

### Running the Script

**For OpenAI version:**
```bash
python linkedin_scraper.py
```

**For Groq version (FREE):**
```bash
python linkedin_scraper_groq.py
```

### Example Workflow

1. Run the script
2. Enter LinkedIn profile URL when prompted:
   ```
   Enter LinkedIn profile URL: https://www.linkedin.com/in/username/
   ```
3. Wait for automatic login (may require manual verification on first run)
4. Script will scrape profile and generate email
5. Results saved to `outputs/ProfileName_YYYYMMDD_HHMMSS.json`
6. Logs saved to `logs/linkedin_scraper_YYYYMMDD_HHMMSS.log`

### Output Structure

**Folder Organization:**
```
linkedin-email-generator/
├── outputs/
│   ├── John_Doe_20251130_201045.json
│   ├── Jane_Smith_20251130_202130.json
│   └── error_20251130_203245.json
└── logs/
    ├── linkedin_scraper_20251130_201040.log
    └── linkedin_scraper_20251130_203240.log
```

Files are automatically named using:
- Profile name (sanitized, max 50 characters)
- Timestamp for uniqueness
- Easy to search and organize

### Sample Output

```json
{
  "name": "John Doe",
  "title": "Software Engineer @ Google",
  "company": "Google",
  "about": "Passionate about AI and cloud computing with 5 years of experience...",
  "email": {
    "subject": "Impressed by Your AI Work at Google",
    "body": "Hi John,\n\nI came across your profile and was impressed by your focus on AI and cloud technologies..."
  }
}
```

## Troubleshooting

### ChromeDriver Issues

If you get `[WinError 193]` error:

**Option 1: Delete cache and retry**
```bash
rmdir /s C:\Users\Python\.wdm\drivers\chromedriver
python linkedin_scraper_groq.py
```

**Option 2: Manual ChromeDriver (Recommended)**
1. Check Chrome version: `chrome://settings/help`
2. Download matching ChromeDriver: https://googlechromelabs.github.io/chrome-for-testing/
3. Download **win64** version
4. Extract `chromedriver.exe` to project folder
5. Script will automatically detect and use it

### LinkedIn Verification

On first run, LinkedIn may ask for verification (email code or CAPTCHA):
- Complete verification manually in the browser
- Press Enter in terminal to continue
- Subsequent runs won't require verification

### API Rate Limits

**OpenAI:**
- Free tier has low limits
- Requires $5 minimum credit
- ~2-3 seconds per email

**Groq (Recommended):**
- Completely free
- High rate limits (6000 requests/minute)
- ~0.5 seconds per email (faster!)

## API Comparison

| Feature | OpenAI | Groq |
|---------|--------|------|
| Cost | Paid ($5+ required) | 100% FREE |
| Speed | 2-3 seconds | 0.5 seconds |
| Model | GPT-3.5-turbo | Llama 3.3 70B |
| Rate Limit | Low on free tier | Very high |
| Setup | Credit card required | Just email signup |
| Quality | Excellent | Excellent |

## Features Explained

### Logging System
- All operations logged with timestamps
- Separate log file for each run
- Helps debug issues and track history
- Both file and console output

### Error Handling
- Graceful failures with clear messages
- Automatic retries for API calls
- Multiple selector fallbacks for scraping
- Validates all extracted data

### Anti-Detection
- Removes webdriver flags
- Simulates human behavior
- Real browser session
- Proper delays between actions

## Important Notes

- **LinkedIn Terms of Service**: Use responsibly and respect LinkedIn's terms
- **Rate Limiting**: Don't scrape too many profiles rapidly
- **First Run**: May require manual verification
- **Profile Visibility**: Target profiles must be viewable with your account
- **ChromeDriver**: Auto-installs but manual installation is more reliable

## File Outputs

**Organized Structure:**
- `outputs/ProfileName_YYYYMMDD_HHMMSS.json` - Profile data and generated email
- `logs/linkedin_scraper_YYYYMMDD_HHMMSS.log` - Detailed execution logs
- Folders automatically created on first run
- Profile names sanitized (removes special characters)
- Timestamp ensures no file conflicts

**Example Output Files:**
```
outputs/John_Doe_20251130_143022.json
outputs/Sarah_Johnson_20251130_145130.json
logs/linkedin_scraper_20251130_143015.log
```

## Security

- Never commit `.env` file to Git
- Keep API keys private
- Use strong LinkedIn password
- Enable 2FA on LinkedIn account

## Common Issues

### 1. Status 999 Error
**Solution:** Script uses Selenium to bypass this by logging in like a real user

### 2. Name Not Extracted
**Solution:** Script tries multiple selectors automatically

### 3. OpenAI Quota Exceeded
**Solution:** Switch to Groq (free) or add credits to OpenAI account

### 4. ChromeDriver Mismatch
**Solution:** Download correct version manually or delete cache

## Support

For issues or questions:
1. Check log files for detailed error messages
2. Ensure all environment variables are set correctly
3. Verify API keys are valid
4. Make sure Chrome browser is installed

## License

This project is for educational purposes. Use responsibly and in accordance with LinkedIn's Terms of Service.

## Recommendation

**Use the Groq version** (`linkedin_scraper_groq.py`) - it's free, faster, and has higher rate limits than OpenAI!