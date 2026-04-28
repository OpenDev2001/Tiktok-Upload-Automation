class TikTokLocators:
    CREATE_BUTTON_ACCESSIBILITY_IDS = ["Create", "create", "Post", "+"]
    CREATE_BUTTON_XPATHS = [
        "//*[@text='POST' or @content-desc='POST']",
        "//*[@text='Create' or @content-desc='Create']",
        "//*[@text='Dang' or @content-desc='Dang']",
    ]

    GALLERY_BUTTON_XPATHS = [
        "//*[@resource-id='com.zhiliaoapp.musically:id/upload_hot_area']",
        "(//android.widget.ImageView)[last()]",
        "//*[@content-desc='Gallery' or @content-desc='Album']",
    ]

    VIDEOS_TAB_TEXTS = ["Videos", "Video", "VIDEOS"]
    UPLOAD_TAB_TEXTS = ["Upload", "Tai len"]
    NEXT_BUTTON_TEXTS = ["Next", "Tiep", "Continue"]
    POST_BUTTON_TEXTS = ["Post", "Dang"]
    POST_BUTTON_XPATHS = [
        "//*[@resource-id='com.zhiliaoapp.musically:id/c5x']",
        "//android.widget.Button[@content-desc='Post']",
        "//*[@text='Post' and @clickable='true']",
    ]

    CAPTION_INPUT_XPATHS = [
        "//android.widget.EditText",
        "//*[@text='Add description...']",
        "//*[contains(@text, 'Describe') or contains(@text, 'Mo ta')]",
    ]

    VIDEO_ITEM_XPATHS = [
        "//androidx.recyclerview.widget.RecyclerView//*[@clickable='true']",
        "//android.widget.GridView//*[@clickable='true']",
        "(//android.widget.ImageView)[1]",
    ]
