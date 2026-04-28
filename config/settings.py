APPIUM_SERVER_URL = "http://127.0.0.1:4723"

DESIRED_CAPABILITIES = {
    "platformName": "Android",
    "deviceName": "AndroidDevice",
    "automationName": "UiAutomator2",
    "appPackage": "com.zhiliaoapp.musically",
    "appActivity": "com.ss.android.ugc.aweme.splash.SplashActivity",
    "appWaitActivity": "*",
    "noReset": True,
    "newCommandTimeout": 180,
}

AUTO_PUSH_TO_PHONE = True
PC_VIDEO_PATH = r"E:\lose_you.mp4"
PHONE_VIDEO_DIR = "/sdcard/DCIM/Camera"
PHONE_VIDEO_DIR_CANDIDATES = [
    "/sdcard/DCIM/Camera",
    "/sdcard/Movies",
    "/sdcard/Download",
]

CAPTION_TEXT = "Lost you piano"
HASHTAGS = ["#tiktok", "#video", "#piano"]
WAIT_TIMEOUT = 25
