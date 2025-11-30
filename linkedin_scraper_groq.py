import os
import json
import time
import logging
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.common.exceptions import TimeoutException, NoSuchElementException
from webdriver_manager.chrome import ChromeDriverManager
from groq import Groq
from dotenv import load_dotenv

load_dotenv()

os.makedirs("logs", exist_ok=True)
os.makedirs("outputs", exist_ok=True)

logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s - %(levelname)s - %(message)s",
    handlers=[
        logging.FileHandler(
            f'logs/linkedin_scraper_{datetime.now().strftime("%Y%m%d_%H%M%S")}.log'
        ),
        logging.StreamHandler(),
    ],
)
logger = logging.getLogger(__name__)


class LinkedInScraper:
    def __init__(self):
        self.email = os.getenv("LINKEDIN_EMAIL")
        self.password = os.getenv("LINKEDIN_PASSWORD")
        self.groq_api_key = os.getenv("GROQ_API_KEY")

        if not all([self.email, self.password, self.groq_api_key]):
            logger.error("Missing required environment variables in .env file")
            raise ValueError("Missing required environment variables in .env file")

        self.driver = None
        self.client = Groq(api_key=self.groq_api_key)
        logger.info("LinkedInScraper initialized successfully with Groq API")

    def setup_driver(self):
        logger.info("Setting up Chrome driver")
        options = webdriver.ChromeOptions()
        options.add_argument("--start-maximized")
        options.add_argument("--disable-blink-features=AutomationControlled")
        options.add_experimental_option("excludeSwitches", ["enable-automation"])
        options.add_experimental_option("useAutomationExtension", False)

        local_driver = os.path.join(os.getcwd(), "chromedriver.exe")

        if os.path.exists(local_driver):
            logger.info(f"Using local ChromeDriver: {local_driver}")
            service = Service(local_driver)
            self.driver = webdriver.Chrome(service=service, options=options)
        else:
            logger.info("Using WebDriver Manager to download ChromeDriver")
            try:
                driver_path = ChromeDriverManager().install()
                logger.info(f"ChromeDriver path: {driver_path}")
                service = Service(driver_path)
                self.driver = webdriver.Chrome(service=service, options=options)
            except Exception as e:
                logger.error(f"Failed with WebDriver Manager: {str(e)}")
                logger.info("Trying system ChromeDriver...")
                self.driver = webdriver.Chrome(options=options)

        self.driver.execute_script(
            "Object.defineProperty(navigator, 'webdriver', {get: () => undefined})"
        )
        logger.info("Chrome driver setup completed")

    def login(self):
        try:
            logger.info("Navigating to LinkedIn login page")
            self.driver.get("https://www.linkedin.com/login")
            time.sleep(2)

            logger.info("Entering login credentials")
            email_field = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.ID, "username"))
            )
            email_field.send_keys(self.email)

            password_field = self.driver.find_element(By.ID, "password")
            password_field.send_keys(self.password)

            login_button = self.driver.find_element(
                By.CSS_SELECTOR, 'button[type="submit"]'
            )
            login_button.click()

            time.sleep(5)

            if (
                "feed" in self.driver.current_url
                or "checkpoint" not in self.driver.current_url
            ):
                logger.info("Login successful")
                return True
            else:
                logger.warning("Manual verification may be required")
                print("Press Enter after completing verification...")
                input()
                return True

        except Exception as e:
            logger.error(f"Login failed: {str(e)}")
            raise Exception(f"Login failed: {str(e)}")

    def scrape_profile(self, profile_url):
        try:
            logger.info(f"Navigating to profile: {profile_url}")
            self.driver.get(profile_url)
            time.sleep(3)

            data = {"name": None, "title": None, "company": None, "about": None}

            try:
                name_selectors = [
                    "h1.text-heading-xlarge",
                    "h1.inline.t-24.v-align-middle.break-words",
                    'h1[class*="text-heading"]',
                    "div.ph5 h1",
                ]

                for selector in name_selectors:
                    try:
                        name_element = WebDriverWait(self.driver, 5).until(
                            EC.presence_of_element_located((By.CSS_SELECTOR, selector))
                        )
                        data["name"] = name_element.text.strip()
                        if data["name"]:
                            logger.info(f"Extracted name: {data['name']}")
                            break
                    except:
                        continue

                if not data["name"]:
                    data["name"] = "Unknown"
                    logger.warning("Failed to extract name with all selectors")

            except Exception as e:
                data["name"] = "Unknown"
                logger.warning(f"Name extraction error: {str(e)}")

            try:
                title_selectors = [
                    "div.text-body-medium",
                    "div.mt1.text-body-medium",
                    'div[class*="text-body-medium"]',
                ]

                for selector in title_selectors:
                    try:
                        title_element = self.driver.find_element(
                            By.CSS_SELECTOR, selector
                        )
                        data["title"] = title_element.text.strip()
                        if data["title"]:
                            break
                    except:
                        continue

                if data["title"]:
                    if " @" in data["title"]:
                        parts = data["title"].split(" @")
                        if len(parts) > 1:
                            data["company"] = parts[1].split("|")[0].strip()
                    elif " at " in data["title"]:
                        data["company"] = (
                            data["title"].split(" at ")[-1].split("|")[0].strip()
                        )

                    logger.info(f"Extracted title: {data['title']}")
                    logger.info(f"Extracted company: {data['company']}")
                else:
                    data["title"] = "Not specified"
                    data["company"] = "Not specified"

            except:
                data["title"] = "Not specified"
                data["company"] = "Not specified"
                logger.warning("Failed to extract title/company")

            try:
                logger.info("Attempting to extract About section")

                see_more_buttons = [
                    '//button[contains(@aria-label, "see more") and contains(@aria-label, "bout")]',
                    '//button[contains(@aria-label, "See more") and contains(@aria-label, "bout")]',
                    '//div[@id="about"]//button[contains(@aria-label, "see more")]',
                    '//section[contains(@class, "artdeco-card")]//button[contains(., "see more")]',
                ]

                clicked = False
                for xpath in see_more_buttons:
                    try:
                        see_more = self.driver.find_element(By.XPATH, xpath)
                        self.driver.execute_script(
                            "arguments[0].scrollIntoView(true);", see_more
                        )
                        time.sleep(1)
                        see_more.click()
                        time.sleep(2)
                        clicked = True
                        logger.info("Clicked 'see more' button for About section")
                        break
                    except:
                        continue

                if clicked:
                    about_selectors = [
                        'div.display-flex.ph5.pv3 div[class*="inline-show-more-text"] span[aria-hidden="true"]',
                        'div.pv-shared-text-with-see-more span[aria-hidden="true"]',
                        'div[class*="inline-show-more-text--expanded"] span[aria-hidden="true"]',
                    ]

                    for selector in about_selectors:
                        try:
                            about_element = self.driver.find_element(
                                By.CSS_SELECTOR, selector
                            )
                            data["about"] = about_element.text.strip()
                            if data["about"] and len(data["about"]) > 50:
                                logger.info(
                                    f"Extracted full About section ({len(data['about'])} characters)"
                                )
                                break
                        except:
                            continue

                if not data["about"] or len(data["about"]) < 50:
                    logger.info("Trying alternative About section extraction")
                    about_selectors_fallback = [
                        '//section[contains(@class, "artdeco-card")]//div[contains(@class, "inline-show-more-text")]//span[@aria-hidden="true"]',
                        '//div[@id="about"]//following-sibling::div//span[@aria-hidden="true"]',
                    ]

                    for xpath in about_selectors_fallback:
                        try:
                            about_element = self.driver.find_element(By.XPATH, xpath)
                            data["about"] = about_element.text.strip()
                            if data["about"] and len(data["about"]) > 50:
                                logger.info(
                                    f"Extracted About section from fallback ({len(data['about'])} characters)"
                                )
                                break
                        except:
                            continue

                if not data["about"]:
                    data["about"] = "No about section found"
                    logger.warning("Failed to extract About section")

            except Exception as e:
                data["about"] = "No about section found"
                logger.warning(f"About section extraction error: {str(e)}")

            logger.info("Profile scraping completed successfully")
            return data

        except Exception as e:
            logger.error(f"Scraping failed: {str(e)}")
            raise Exception(f"Scraping failed: {str(e)}")

    def generate_email(self, profile_data):
        try:
            logger.info("Generating personalized email using Groq API")
            prompt = f"""Generate a personalized professional email based on this LinkedIn profile:

Name: {profile_data['name']}
Title: {profile_data['title']}
Company: {profile_data['company']}
About: {profile_data['about']}

Create a compelling email with:
1. An engaging subject line
2. A professional but friendly email body that references specific details from their profile
3. Keep it concise (3-4 paragraphs max)

Return ONLY a JSON object with this exact structure (no markdown, no explanation):
{{
  "subject": "your subject line here",
  "body": "your email body here"
}}"""

            chat_completion = self.client.chat.completions.create(
                messages=[
                    {
                        "role": "system",
                        "content": "You are a professional email writer. Always respond with valid JSON only, no markdown formatting.",
                    },
                    {"role": "user", "content": prompt},
                ],
                model="llama-3.3-70b-versatile",
                temperature=0.7,
                max_tokens=1024,
                response_format={"type": "json_object"},
            )

            email_content = chat_completion.choices[0].message.content.strip()
            logger.info(f"Raw API response: {email_content[:200]}")

            if not email_content:
                raise ValueError("Empty response from Groq API")

            if email_content.startswith("```"):
                email_content = (
                    email_content.replace("```json", "").replace("```", "").strip()
                )

            email_data = json.loads(email_content)

            if "subject" not in email_data or "body" not in email_data:
                raise ValueError("Invalid JSON structure - missing subject or body")

            logger.info("Email generation completed successfully")
            return email_data

        except json.JSONDecodeError as e:
            logger.error(f"JSON parsing failed: {str(e)}")
            logger.error(
                f"Response content: {email_content if 'email_content' in locals() else 'No content'}"
            )
            raise Exception(f"Email generation failed: Invalid JSON response")
        except Exception as e:
            logger.error(f"Email generation failed: {str(e)}")
            raise Exception(f"Email generation failed: {str(e)}")

    def process_profile(self, profile_url):
        try:
            logger.info(f"Processing profile: {profile_url}")

            profile_data = self.scrape_profile(profile_url)
            logger.info(f"Profile data scraped for: {profile_data['name']}")

            email_data = self.generate_email(profile_data)
            logger.info("Personalized email generated")

            result = {
                "name": profile_data["name"],
                "title": profile_data["title"],
                "company": profile_data["company"],
                "about": profile_data["about"],
                "email": email_data,
            }

            return result

        except Exception as e:
            logger.error(f"Process failed: {str(e)}")
            return {"error": str(e), "profile_url": profile_url}

    def close(self):
        if self.driver:
            self.driver.quit()
            logger.info("Browser closed")


def sanitize_filename(name):
    name = re.sub(r'[<>:"/\\|?*]', "", name)
    name = name.strip()
    name = name[:50]
    return name if name else "unknown"


def main():
    logger.info("Application started")
    profile_url = input("Enter LinkedIn profile URL: ").strip()

    if not profile_url.startswith("https://www.linkedin.com/in/"):
        logger.error("Invalid LinkedIn profile URL provided")
        print("Invalid LinkedIn profile URL")
        return

    scraper = LinkedInScraper()

    try:
        logger.info("Starting LinkedIn scraper")
        scraper.setup_driver()
        scraper.login()

        result = scraper.process_profile(profile_url)

        print("\n" + "=" * 60)
        print("RESULT")
        print("=" * 60)
        print(json.dumps(result, indent=2, ensure_ascii=False))

        if "error" not in result:
            profile_name = sanitize_filename(result.get("name", "unknown"))
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            output_file = f"outputs/{profile_name}_{timestamp}.json"
        else:
            output_file = (
                f'outputs/error_{datetime.now().strftime("%Y%m%d_%H%M%S")}.json'
            )

        with open(output_file, "w", encoding="utf-8") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        logger.info(f"Result saved to {output_file}")
        print(f"\nResult saved to {output_file}")

    except Exception as e:
        logger.error(f"Application error: {str(e)}")
        print(f"\nError: {str(e)}")

    finally:
        scraper.close()
        logger.info("Application finished")


if __name__ == "__main__":
    main()
