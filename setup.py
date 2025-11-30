import os
import sys


def create_folders():
    folders = ["logs", "outputs"]
    for folder in folders:
        os.makedirs(folder, exist_ok=True)
        print(f"Created folder: {folder}/")


def create_env_file():
    if os.path.exists(".env"):
        print(".env file already exists. Skipping creation.")
        return

    print("\nCreating .env file...")
    print("Choose your AI provider:")
    print("1. Groq (FREE - Recommended)")
    print("2. OpenAI (Paid)")

    choice = input("Enter choice (1 or 2): ").strip()

    linkedin_email = input("Enter your LinkedIn email: ").strip()
    linkedin_password = input("Enter your LinkedIn password: ").strip()

    if choice == "1":
        groq_key = input("Enter your Groq API key: ").strip()
        env_content = f"""GROQ_API_KEY={groq_key}
LINKEDIN_EMAIL={linkedin_email}
LINKEDIN_PASSWORD={linkedin_password}"""
    else:
        openai_key = input("Enter your OpenAI API key: ").strip()
        env_content = f"""OPENAI_API_KEY={openai_key}
LINKEDIN_EMAIL={linkedin_email}
LINKEDIN_PASSWORD={linkedin_password}"""

    with open(".env", "w") as f:
        f.write(env_content)

    print(".env file created successfully!")


def main():
    print("=" * 60)
    print("LinkedIn Email Generator - Setup Script")
    print("=" * 60)

    create_folders()
    print("\nFolders created successfully!")

    create_env = input("\nDo you want to create .env file? (y/n): ").strip().lower()
    if create_env == "y":
        create_env_file()

    print("\n" + "=" * 60)
    print("Setup completed!")
    print("=" * 60)
    print("\nNext steps:")
    print("1. Install dependencies: pip install -r requirements.txt")
    print("2. Run the script:")
    print("   - For Groq (FREE): python linkedin_scraper_groq.py")
    print("   - For OpenAI: python linkedin_scraper.py")
    print("\nGet API keys:")
    print("- Groq (FREE): https://console.groq.com/")
    print("- OpenAI: https://platform.openai.com/")


if __name__ == "__main__":
    main()
