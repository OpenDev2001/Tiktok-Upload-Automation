from __future__ import annotations

import os
import subprocess
from pathlib import Path
from typing import Iterable

from appium import webdriver
from appium.options.android import UiAutomator2Options
from appium.webdriver.common.appiumby import AppiumBy
from selenium.common.exceptions import (
    NoSuchElementException,
    StaleElementReferenceException,
    TimeoutException,
)
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import WebDriverWait

from config.locators import TikTokLocators
from config.settings import (
    APPIUM_SERVER_URL,
    AUTO_PUSH_TO_PHONE,
    CAPTION_TEXT,
    DESIRED_CAPABILITIES,
    HASHTAGS,
    PC_VIDEO_PATH,
    PHONE_VIDEO_DIR,
    PHONE_VIDEO_DIR_CANDIDATES,
    WAIT_TIMEOUT,
)
from utils.logger import setup_logger


class TikTokUploader:
    def __init__(self) -> None:
        self.logger = setup_logger()
        self.phone_video_path = ""

        options = UiAutomator2Options().load_capabilities(DESIRED_CAPABILITIES)
        self.driver = webdriver.Remote(APPIUM_SERVER_URL, options=options)
        self.wait = WebDriverWait(self.driver, WAIT_TIMEOUT)

    def close(self) -> None:
        self.driver.quit()

    def _run_cmd(self, args: list[str]) -> str:
        result = subprocess.run(args, capture_output=True, text=True, check=False)
        if result.returncode != 0:
            raise RuntimeError(f"Command failed: {' '.join(args)} | {result.stderr.strip()}")
        return result.stdout.strip()

    def prepare_video_on_phone(self) -> None:
        pc_file = Path(PC_VIDEO_PATH)
        if not pc_file.exists():
            raise FileNotFoundError(f"PC video not found: {pc_file}")

        candidate_dirs = []
        if PHONE_VIDEO_DIR:
            candidate_dirs.append(PHONE_VIDEO_DIR)
        for value in PHONE_VIDEO_DIR_CANDIDATES:
            if value and value not in candidate_dirs:
                candidate_dirs.append(value)

        if not AUTO_PUSH_TO_PHONE:
            phone_path = f"{candidate_dirs[0].rstrip('/')}/{pc_file.name}"
            self.phone_video_path = phone_path
            self.logger.info("AUTO_PUSH_TO_PHONE=False, bo qua push. Dung file tren phone: %s", phone_path)
            return

        self.logger.info("Kiem tra ket noi adb...")
        devices_output = self._run_cmd(["adb", "devices"])
        if "\tdevice" not in devices_output:
            raise RuntimeError("Khong co thiet bi Android online trong adb devices")

        last_error = ""
        for directory in candidate_dirs:
            phone_path = f"{directory.rstrip('/')}/{pc_file.name}"
            try:
                self.logger.info("Dang push video vao: %s", directory)
                self._run_cmd(["adb", "push", str(pc_file), phone_path])
                self._run_cmd(
                    [
                        "adb",
                        "shell",
                        "am",
                        "broadcast",
                        "-a",
                        "android.intent.action.MEDIA_SCANNER_SCAN_FILE",
                        "-d",
                        f"file://{phone_path}",
                    ]
                )
                self._run_cmd(["adb", "shell", "ls", phone_path])
                self.phone_video_path = phone_path
                self.logger.info("Push thanh cong. Phone video path: %s", self.phone_video_path)
                return
            except Exception as exc:
                last_error = str(exc)
                self.logger.info("Push that bai voi thu muc %s: %s", directory, exc)

        raise RuntimeError(f"Khong the push video vao cac thu muc ung vien. Loi cuoi: {last_error}")

    def _click_by_accessibility_candidates(self, candidates: Iterable[str]) -> bool:
        for value in candidates:
            try:
                element = self.wait.until(
                    EC.element_to_be_clickable((AppiumBy.ACCESSIBILITY_ID, value))
                )
                element.click()
                return True
            except TimeoutException:
                continue
        return False

    def _click_by_xpath_candidates(self, xpaths: Iterable[str]) -> bool:
        for xpath in xpaths:
            for _ in range(3):
                try:
                    element = self.wait.until(EC.presence_of_element_located((AppiumBy.XPATH, xpath)))
                    if element.is_displayed() and element.is_enabled():
                        element.click()
                        return True
                except (TimeoutException, StaleElementReferenceException, NoSuchElementException):
                    continue
        return False

    def _click_by_text_candidates(self, candidates: Iterable[str]) -> bool:
        for value in candidates:
            xpath = f"//*[@text='{value}' or @content-desc='{value}']"
            for _ in range(3):
                try:
                    element = self.wait.until(EC.presence_of_element_located((AppiumBy.XPATH, xpath)))
                    if element.is_displayed() and element.is_enabled():
                        element.click()
                        return True
                except (TimeoutException, StaleElementReferenceException, NoSuchElementException):
                    continue
        return False

    def _dismiss_possible_popups(self) -> None:
        popup_texts = ["Allow", "Cho phep", "Not now", "De sau", "Skip", "Bo qua"]
        for text in popup_texts:
            xpath = f"//*[@text='{text}' or @content-desc='{text}']"
            try:
                self.driver.find_element(AppiumBy.XPATH, xpath).click()
                self.logger.info("Da xu ly pop-up: %s", text)
            except Exception:
                pass

    def open_tiktok(self) -> None:
        self.logger.info("Dang mo TikTok...")
        app_package = DESIRED_CAPABILITIES["appPackage"]
        app_activity = DESIRED_CAPABILITIES["appActivity"]
        try:
            self.driver.activate_app(app_package)
        except Exception:
            self.driver.start_activity(app_package, app_activity)
        self._dismiss_possible_popups()

    def tap_create_button(self) -> None:
        self.logger.info("Dang nhan nut dang bai (+)...")
        if self._click_by_accessibility_candidates(TikTokLocators.CREATE_BUTTON_ACCESSIBILITY_IDS):
            return
        if self._click_by_xpath_candidates(TikTokLocators.CREATE_BUTTON_XPATHS):
            return
        raise RuntimeError("Khong tim thay nut Create/+")

    def tap_gallery_button(self) -> None:
        self.logger.info("Dang mo Gallery tu man hinh quay...")
        try:
            upload_hot_area = self.wait.until(
                EC.element_to_be_clickable(
                    (AppiumBy.ID, "com.zhiliaoapp.musically:id/upload_hot_area")
                )
            )
            upload_hot_area.click()
            return
        except (TimeoutException, StaleElementReferenceException):
            pass

        if not self._click_by_xpath_candidates(TikTokLocators.GALLERY_BUTTON_XPATHS):
            raise RuntimeError("Khong tim thay nut mo Gallery/Album")

    def tap_videos_tab(self) -> None:
        self.logger.info("Dang chon tab Videos...")
        if not self._click_by_text_candidates(TikTokLocators.VIDEOS_TAB_TEXTS):
            self.logger.info("Khong thay tab Videos, co the dang o dung danh sach video roi.")

    def select_video(self) -> None:
        self.logger.info("Dang chon video tren gallery...")
        file_name = os.path.basename(self.phone_video_path)
        if file_name:
            xpath_by_name = f"//*[contains(@text, '{file_name}') or contains(@content-desc, '{file_name}')]"
            try:
                self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, xpath_by_name))).click()
                self.logger.info("Da chon video theo ten file: %s", file_name)
                return
            except TimeoutException:
                self.logger.info("Khong tim thay video theo ten file, fallback chon item dau tien.")

        # TikTok thuong khong hien ten file tren thumbnail; uu tien chon video moi nhat.
        latest_video_xpath = (
            "(//androidx.recyclerview.widget.RecyclerView//*[@clickable='true' and @enabled='true'])[1]"
        )
        try:
            self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, latest_video_xpath))).click()
            self.logger.info("Da chon video dau danh sach (thuong la moi nhat).")
            return
        except TimeoutException:
            pass

        for xpath in TikTokLocators.VIDEO_ITEM_XPATHS:
            try:
                self.wait.until(EC.element_to_be_clickable((AppiumBy.XPATH, xpath))).click()
                return
            except TimeoutException:
                continue

        raise RuntimeError("Khong chon duoc video trong gallery")

    def pass_edit_steps(self) -> None:
        self.logger.info("Dang nhan Next qua man hinh chinh sua...")
        for _ in range(4):
            clicked = self._click_by_text_candidates(TikTokLocators.NEXT_BUTTON_TEXTS)
            if not clicked:
                break

    def input_caption(self) -> None:
        caption = CAPTION_TEXT.strip()
        if HASHTAGS:
            caption = f"{caption} {' '.join(HASHTAGS)}".strip()

        self.logger.info("Dang nhap caption...")
        for xpath in TikTokLocators.CAPTION_INPUT_XPATHS:
            try:
                input_el = self.wait.until(EC.presence_of_element_located((AppiumBy.XPATH, xpath)))
                input_el.click()
                input_el.clear()
                input_el.send_keys(caption)
                return
            except TimeoutException:
                continue

        self.logger.info("Khong tim thay o caption, bo qua buoc nhap caption.")

    def post_video(self) -> None:
        self.logger.info("Dang nhan Post...")
        if self._click_by_text_candidates(TikTokLocators.POST_BUTTON_TEXTS):
            return
        if self._click_by_xpath_candidates(TikTokLocators.POST_BUTTON_XPATHS):
            return
        if self._click_by_accessibility_candidates(TikTokLocators.POST_BUTTON_TEXTS):
            return
        if self._click_by_xpath_candidates(["//*[@text='Drafts']/following::*[@clickable='true'][1]"]):
            return
        raise RuntimeError("Khong tim thay nut Post")

    def ensure_post_screen(self) -> None:
        self.logger.info("Dang xac nhan man hinh dang bai...")
        try:
            self.wait.until(
                lambda d: len(d.find_elements(AppiumBy.XPATH, "//*[@text='Post']")) > 0
                and len(d.find_elements(AppiumBy.XPATH, "//*[@text='Drafts']")) > 0
            )
        except TimeoutException:
            self.logger.info("Khong xac nhan duoc bang cap Post+Drafts, van thu tiep tuc dang.")

    def run(self) -> None:
        try:
            self.logger.info("Bat dau flow: PC -> Phone -> TikTok upload")
            self.prepare_video_on_phone()
            self.open_tiktok()
            self.tap_create_button()
            self.tap_gallery_button()
            self.tap_videos_tab()
            self.select_video()
            self.pass_edit_steps()
            self.ensure_post_screen()
            self.input_caption()
            self.post_video()
            self.logger.info("Hoan tat upload video len TikTok")
        except Exception as exc:
            self.logger.exception("Upload that bai: %s", exc)
            raise
