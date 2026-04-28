from core.uploader import TikTokUploader


def main() -> None:
    uploader = TikTokUploader()
    try:
        uploader.run()
    finally:
        uploader.close()


if __name__ == "__main__":
    main()
