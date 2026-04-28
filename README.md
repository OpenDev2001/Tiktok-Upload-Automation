# TikTok Auto Upload (Appium - Android)

## Flow

1. Doc `PC_VIDEO_PATH`.
2. Push video tu PC sang phone (`/sdcard/...`) bang `adb push`.
3. Chay media scan de TikTok nhan file moi.
4. Mo TikTok -> bam `+` -> mo Gallery.
5. Chon tab `Videos`.
6. Chon dung video vua push (uu tien theo ten file).
7. Bam `Next` -> nhap caption + hashtags -> bam `Post`.

## Cau hinh

Sua file `auto_upload_video/config/settings.py`:

- `PC_VIDEO_PATH`: duong dan file tren may tinh.
- `PHONE_VIDEO_DIR`: thu muc dich tren phone.
- `AUTO_PUSH_TO_PHONE=True`: tu dong push truoc khi upload.

Vi du:

```python
PC_VIDEO_PATH = r"C:\videos\my_clip.mp4"
PHONE_VIDEO_DIR = "/sdcard/DCIM/Camera"
```

## Chay

```bash
pip install Appium-Python-Client selenium
cd auto_upload_video
python main.py
```

## Yeu cau moi truong

- Da cai `adb` va co trong `PATH`.
- `adb devices` phai thay thiet bi o trang thai `device`.
- TikTok da dang nhap truoc (`noReset=True`).
