import time
import os
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager

# ==========================================
# [설정] GitHub Secrets에서 계정 정보를 가져옵니다.
# ==========================================
ACCOUNTS = []
for i in range(1, 11):
    user_id = os.getenv(f"USER_ID_{i}")
    user_pw = os.getenv(f"USER_PW_{i}")
    if user_id and user_pw:
        ACCOUNTS.append({"id": user_id, "pw": user_pw})
# ==========================================

def process_account(account, index, total_count):
    user_id = account["id"]
    user_pw = account["pw"]
    
    prefix = f"[{index}/{total_count} : {user_id}]"
    print(f"{prefix} 작업을 시작합니다.")
    
    chrome_options = Options()
    chrome_options.add_argument("--headless") 
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1280,1024")
    chrome_options.add_argument("user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")

    driver = None
    try:
        service = Service(ChromeDriverManager().install())
        driver = webdriver.Chrome(service=service, options=chrome_options)
        wait = WebDriverWait(driver, 15)

        # 1. 로그인 페이지 접속
        driver.get("https://iiac.hricube.co.kr/user/v2/login/LoginFormV2.do")

        # 2. 로그인 정보 입력
        wait.until(EC.presence_of_element_located((By.ID, "loginId"))).send_keys(user_id)
        driver.find_element(By.ID, "loginPwd").send_keys(user_pw)
        
        # 로그인 버튼 클릭
        try:
            driver.find_element(By.CLASS_NAME, "btn_login").click()
        except:
            driver.find_element(By.ID, "loginPwd").send_keys("\n")
        
        # 3. 알림창 처리 (중복 로그인 등)
        try:
            WebDriverWait(driver, 5).until(EC.alert_is_present())
            alert = driver.switch_to.alert
            print(f"{prefix} 알림창 감지: {alert.text}")
            alert.accept() # '확인' 클릭
            print(f"{prefix} 알림창 확인 버튼을 눌렀습니다.")
        except:
            pass

        # 4. 스탬프 적립 실행
        print(f"{prefix} 로그인 후 페이지 로딩 대기 (10초)...")
        time.sleep(10) # 접속 제한을 피하기 위해 대기 시간을 늘렸습니다.

        try:
            driver.execute_script("goPopupStampSave();")
            print(f"{prefix} 🎉 스탬프 적립 명령 전송 완료!")
            time.sleep(3)
        except Exception as e:
            print(f"{prefix} ❌ 적립 함수 호출 실패 (로그인 여부 확인 필요): {e}")

    except Exception as e:
        print(f"{prefix} ❌ 시스템 오류: {e}")
        
    finally:
        if driver:
            driver.quit()
            print(f"{prefix} 브라우저를 종료하고 5초간 휴식합니다...")
            time.sleep(5) # 계정 전환 사이의 간격

def run_iiac_automation():
    if not ACCOUNTS:
        print("❌ 실행할 계정 정보가 없습니다. Secrets 설정을 확인하세요.")
        return

    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] 순차적 스탬프 적립 시작 (총 {len(ACCOUNTS)}개)")
    
    # 병렬(ThreadPoolExecutor)을 제거하고 하나씩 실행합니다.
    for i, acc in enumerate(ACCOUNTS, 1):
        process_account(acc, i, len(ACCOUNTS))

    print(f"\n[{time.strftime('%Y-%m-%d %H:%M:%S')}] 모든 계정 작업 종료!")

if __name__ == "__main__":
    run_iiac_automation()
