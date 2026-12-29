"""Observed top-up labels, operators, and designed-scenario inputs."""

OPERATORS = [
    "همراه اول",
    "ایرانسل",
    "رایتل",
    "شاتل‌موبایل",
]

OPERATOR_IDS = {
    "همراه اول": "1",
    "ایرانسل": "2",
    "رایتل": "3",
    "شاتل‌موبایل": "4",
}

PREFIX_SAMPLES = [
    {"phone": "09101234567", "operator": "همراه اول", "prefix": "0910"},
    {"phone": "09388133350", "operator": "ایرانسل", "prefix": "0938"},
    {"phone": "09211234567", "operator": "رایتل", "prefix": "0921"},
    {"phone": "09981234567", "operator": "شاتل‌موبایل", "prefix": "0998"},
]

OPERATOR_FLOW_SAMPLES = [
    {"phone": "09101234567", "operator": "همراه اول", "needs_sim": True},
    {"phone": "09388133350", "operator": "ایرانسل", "needs_sim": True},
    {"phone": "09211234567", "operator": "رایتل", "needs_sim": True},
    {"phone": "09981234567", "operator": "شاتل‌موبایل", "needs_sim": False},
]

SIM_TYPES = ["دائمی", "اعتباری", "دیتا"]

IRANCELL_POSTPAID_AMOUNTS = [
    "600٬000 ریال",
    "1٬000٬000 ریال",
    "2٬000٬000 ریال",
    "3٬000٬000 ریال",
    "5٬000٬000 ریال",
]

DEFAULT_AMOUNT_LABEL = "600٬000 ریال"
DEFAULT_AMOUNT_RIAL = 600000
IRANCELL_OPERATOR_ID = "2"
SHATEL_OPERATOR_ID = "4"
SHATEL_PHONE = "09981234567"
SHATEL_AMOUNT_RIAL = 11000
POSTPAID_CELL_NUMBER_TYPE = 1
PREPAID_CELL_NUMBER_TYPE = 2
DIRECT_CHARGE_TYPE = 2
AMAZING_CHARGE_TYPE = 1
DIRECT_CHARGE_LABEL = "مستقیم"
AMAZING_CHARGE_LABEL = "شارژ شگفت انگیز"
INTERNET_GATEWAY_LABEL = "درگاه پرداخت اینترنتی"
INTERNET_GATEWAY_FEATURE_NAME = "2"
CREDIT_PAY_BUTTON = "پرداخت سریع با اعتبار"
IPG_PAY_BUTTON = "تایید و پرداخت"
UNSUPPORTED_PHONE_MESSAGE = "شماره وارد شده پشتیبانی نمی‌شود."
INVALID_PREFIX_PHONE = "02112345678"
FAKE_IRANCELL_PHONE = "09350000000"
MCI_PHONE = "09101234567"
IRANCELL_MIN_AMOUNT = 550000
IRANCELL_MAX_AMOUNT = 22000000
IRANCELL_AMOUNT_FACTOR = 1000
PROVIDER_ERROR_MESSAGE = (
    "خطایی در پردازش اطلاعات درخواست شما رخ داده‌است.لطفا پس از چند دقیقه، مجددا تلاش کنید."
)
OFFLINE_TITLE = "مشکل دسترسی به اینترنت"
OFFLINE_RETRY = "تلاش دوباره"
