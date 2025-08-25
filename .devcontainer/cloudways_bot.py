from telegram import Update
from telegram.ext import Application, CommandHandler, ContextTypes
from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
import os
import time
import asyncio

# ------------------- TELEGRAM BOT TOKEN -------------------
BOT_TOKEN = os.getenv('8105791394:AAG4PPggphTHzoI8HpWZvoy2sl_Qw_DYtVU')

# ------------------- CHROME SETUP FOR CODEESPACES -------------------
def setup_chrome_driver():
    chrome_options = Options()
    chrome_options.add_argument('--headless')  # CodeSpaces requires headless
    chrome_options.add_argument('--no-sandbox')
    chrome_options.add_argument('--disable-dev-shm-usage')
    chrome_options.add_argument('--disable-gpu')
    chrome_options.add_argument('--remote-debugging-port=9222')
    
    # CodeSpaces optimized settings
    chrome_options.add_argument('--window-size=1920,1080')
    chrome_options.add_argument('--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36')
    
    try:
        driver = webdriver.Chrome(options=chrome_options)
    except Exception as e:
        print(f"Chrome driver error: {e}")
        # Fallback to WebDriver Manager
        driver = webdriver.Chrome(
            ChromeDriverManager().install(),
            options=chrome_options
        )
    
    return driver

# ------------------- ACCOUNT CREATION FUNCTION -------------------
def create_cloudways_account(email, password):
    driver = None
    try:
        url = f"https://phpstack-1503418-5758174.cloudwaysapps.com/refcw.php?email={email}"
        
        driver = setup_chrome_driver()
        driver.get(url)

        WebDriverWait(driver, 20).until(EC.presence_of_element_located((By.TAG_NAME, "body")))
        time.sleep(2)
        
        # Fill form fields with better error handling
        fields_to_try = ["email", "user_email", "login", "username"]
        for field_name in fields_to_try:
            try:
                email_field = driver.find_element(By.NAME, field_name)
                email_field.clear()
                email_field.send_keys(email)
                print(f"Found email field: {field_name}")
                break
            except:
                continue
        
        # Password fields
        pass_fields_to_try = ["password", "pass", "user_password", "pwd"]
        for field_name in pass_fields_to_try:
            try:
                password_field = driver.find_element(By.NAME, field_name)
                password_field.send_keys(password)
                print(f"Found password field: {field_name}")
                break
            except:
                continue
        
        # Submit button
        submit_selectors = [
            "//button[@type='submit']",
            "//input[@type='submit']",
            "//button[contains(text(),'Sign')]",
            "//button[contains(text(),'Create')]"
        ]
        
        for selector in submit_selectors:
            try:
                submit_button = driver.find_element(By.XPATH, selector)
                submit_button.click()
                print(f"Clicked submit with selector: {selector}")
                break
            except:
                continue
        
        time.sleep(5)
        
        # Check for success
        page_source = driver.page_source.lower()
        if any(word in page_source for word in ['success', 'thank', 'verify', 'confirm']):
            return True, "Account created successfully! Check your email."
        else:
            return True, "Form submitted. Please check your email for verification."
        
    except Exception as e:
        return False, f"Error: {str(e)}"
    finally:
        if driver:
            driver.quit()

# ------------------- TELEGRAM BOT HANDLERS -------------------
async def start_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    await update.message.reply_text(
        "🤖 Cloudways Bot Running on GitHub CodeSpaces!\n\n"
        "Usage: /create email@example.com password123"
    )

async def create_command(update: Update, context: ContextTypes.DEFAULT_TYPE):
    try:
        if len(context.args) < 2:
            await update.message.reply_text("❌ Format: /create email@example.com password123")
            return
        
        email = context.args[0]
        password = context.args[1]
        
        await update.message.reply_text(f"⏳ Creating account for {email}...")
        
        success, message = await asyncio.to_thread(create_cloudways_account, email, password)
        
        if success:
            await update.message.reply_text(f"✅ {message}")
        else:
            await update.message.reply_text(f"❌ {message}")
            
    except Exception as e:
        await update.message.reply_text(f"❌ Error: {str(e)}")

# ------------------- MAIN FUNCTION -------------------
def main():
    if BOT_TOKEN == 'YOUR_TELEGRAM_BOT_TOKEN_HERE':
        print("❌ Please set BOT_TOKEN environment variable in CodeSpaces secrets")
        return
    
    app = Application.builder().token(BOT_TOKEN).build()
    
    app.add_handler(CommandHandler("start", start_command))
    app.add_handler(CommandHandler("create", create_command))
    
    print("🤖 Cloudways Bot Started in CodeSpaces...")
    print("📍 Send /start to your bot on Telegram")
    
    app.run_polling()

if __name__ == "__main__":
    main()
