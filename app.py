import hmac
import hashlib
import requests
import string
import random
import json
import codecs
import time
import os
import threading
import telebot
import urllib3
import base64
from telebot import types
from datetime import datetime
from colorama import Fore, Style
from Crypto.Cipher import AES
from Crypto.Util.Padding import pad

# ================= CONFIGURATION =================
# 1. Put your Bot Token here
BOT_TOKEN = "8538727253:AAEPNnZxCPooGe9NgiUYsuxXmmVerMZXmDw"

# 2. Put your Numeric Telegram ID (Get from @userinfobot)
OWNER_ID = 8306405497 

# 3. Put your Channel Username (MUST START WITH @)
REQUIRED_CHANNEL = "@RGX_TEAM" 

OWNER_USERNAME = "RGX_WONER?text=𝟏𝟎𝟎=𝐂𝐨𝐢𝐧𝐬=৳10" 
COST_PER_ACCOUNT = 1 
POINTS_PER_INVITE = 10 

# Initialize Bot
bot = telebot.TeleBot(BOT_TOKEN)
urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
DB_FILE = "users.json"
CODES_FILE = "codes.json"

# Global Keys
hex_key = "32656534343831396539623435393838343531343130363762323831363231383734643064356437616639643866376530306331653534373135623764316533"
key = bytes.fromhex(hex_key)

# ================= FULL REGION CONFIGURATION =================
REGION_CONFIG = {
    "ME": {"language": "ar", "register_url": "https://loginbp.common.ggbluefox.com/MajorRegister", "login_url": "https://loginbp.common.ggbluefox.com/MajorLogin", "display_name": "🇦🇪 Middle East"},
    "IND": {"language": "hi", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇮🇳 India"},
    "VN": {"language": "vi", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇻🇳 Vietnam"},
    "BR": {"language": "pt", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇧🇷 Brazil"},
    "ID": {"language": "id", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇮🇩 Indonesia"},
    "TH": {"language": "th", "register_url": "https://loginbp.common.ggbluefox.com/MajorRegister", "login_url": "https://loginbp.common.ggbluefox.com/MajorLogin", "display_name": "🇹🇭 Thailand"},
    "BD": {"language": "bn", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇧🇩 Bangladesh"},
    "PK": {"language": "ur", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇵🇰 Pakistan"},
    "EU": {"language": "en", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇪🇺 Europe"},
    "CIS": {"language": "ru", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇷🇺 Russia/CIS"},
    "NA": {"language": "en", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇺🇸 North America"},
    "SAC": {"language": "es", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "👻 South America"},
    "TW": {"language": "zh", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇹🇼 Taiwan"},
    "SG": {"language": "en", "register_url": "https://loginbp.ggblueshark.com/MajorRegister", "login_url": "https://loginbp.ggblueshark.com/MajorLogin", "display_name": "🇸🇬 Singapore"}
}

# ================= DATABASE HELPER =================
def load_data():
    if not os.path.exists(DB_FILE): return {}
    try:
        with open(DB_FILE, 'r') as f: return json.load(f)
    except: return {}

def save_data(data):
    with open(DB_FILE, 'w') as f: json.dump(data, f, indent=4)

def load_codes():
    if not os.path.exists(CODES_FILE): return {}
    try:
        with open(CODES_FILE, 'r') as f: return json.load(f)
    except: return {}

def save_codes(data):
    with open(CODES_FILE, 'w') as f: json.dump(data, f, indent=4)

def get_user_balance(user_id):
    data = load_data()
    return data.get(str(user_id), {}).get("points", 0)

def add_points(user_id, points):
    data = load_data()
    uid = str(user_id)
    if uid not in data: data[uid] = {"points": 0, "invited_by": None}
    data[uid]["points"] += points
    save_data(data)

def deduct_points(user_id, points):
    data = load_data()
    uid = str(user_id)
    if uid in data and data[uid]["points"] >= points:
        data[uid]["points"] -= points
        save_data(data)
        return True
    return False

def register_user(user_id, referrer_id=None):
    data = load_data()
    uid = str(user_id)
    if uid in data: return False
    
    data[uid] = {"points": 0, "invited_by": referrer_id}
    save_data(data)
    
    if referrer_id and referrer_id != uid and referrer_id in data:
        data[referrer_id]["points"] += POINTS_PER_INVITE
        save_data(data)
        try:
            bot.send_message(referrer_id, f"🎉 **New Referral!**\nYou got +{POINTS_PER_INVITE} Point.", parse_mode="Markdown")
        except: pass
    return True

# ================= CRYPTO & API LOGIC =================
def EnC_Vr(N):
    if N < 0: return b''
    H = []
    while True:
        BesTo = N & 0x7F ; N >>= 7
        if N: BesTo |= 0x80
        H.append(BesTo)
        if not N: break
    return bytes(H)

def CrEaTe_VarianT(field_number, value):
    field_header = (field_number << 3) | 0
    return EnC_Vr(field_header) + EnC_Vr(value)

def CrEaTe_LenGTh(field_number, value):
    field_header = (field_number << 3) | 2
    encoded_value = value.encode() if isinstance(value, str) else value
    return EnC_Vr(field_header) + EnC_Vr(len(encoded_value)) + encoded_value

def CrEaTe_ProTo(fields):
    packet = bytearray()    
    for field, value in fields.items():
        if isinstance(value, dict):
            nested_packet = CrEaTe_ProTo(value)
            packet.extend(CrEaTe_LenGTh(field, nested_packet))
        elif isinstance(value, int):
            packet.extend(CrEaTe_VarianT(field, value))           
        elif isinstance(value, str) or isinstance(value, bytes):
            packet.extend(CrEaTe_LenGTh(field, value))           
    return packet

def E_AEs(Pc):
    Z = bytes.fromhex(Pc)
    key_aes = bytes([89, 103, 38, 116, 99, 37, 68, 69, 117, 104, 54, 37, 90, 99, 94, 56])
    iv = bytes([54, 111, 121, 90, 68, 114, 50, 50, 69, 51, 121, 99, 104, 106, 77, 37])
    K = AES.new(key_aes , AES.MODE_CBC , iv)
    return bytes.fromhex(K.encrypt(pad(Z , AES.block_size)).hex())

# Same function, just different input format handling for consistency
def encrypt_api(plain_text_hex):
    return E_AEs(plain_text_hex).hex()

# --- Fancy Name Generator ---
def generate_exponent_number():
    exponent_digits = {'0': '⁰', '1': '¹', '2': '²', '3': '³', '4': '⁴', '5': '⁵', '6': '⁶', '7': '⁷', '8': '⁸', '9': '⁹'}
    number = random.randint(1, 99999)
    number_str = f"{number:05d}"
    return ''.join(exponent_digits[digit] for digit in number_str)

def generate_random_name():
    # Base characters for the start of the name
    chars = string.ascii_letters
    base = ''.join(random.choice(chars) for _ in range(2))
    exponent_part = generate_exponent_number()
    return f"{base}{exponent_part}"

def generate_custom_password():
    return ''.join(random.choice('0123456789ABCDEF') for _ in range(64))

def encode_string(original):
    keystream = [0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30, 0x31, 0x37, 0x30, 0x30, 0x30, 0x30, 0x30, 0x32, 0x30]
    encoded = ""
    for i in range(len(original)):
        encoded += chr(ord(original[i]) ^ keystream[i % len(keystream)])
    return {"open_id": original, "field_14": encoded}

def to_unicode_escaped(s):
    return ''.join(c if 32 <= ord(c) <= 126 else f'\\u{ord(c):04x}' for c in s)

def decode_jwt_token(jwt_token):
    try:
        parts = jwt_token.split('.')
        if len(parts) >= 2:
            payload_part = parts[1]
            padding = 4 - len(payload_part) % 4
            if padding != 4:
                payload_part += '=' * padding
            decoded = base64.urlsafe_b64decode(payload_part)
            data = json.loads(decoded)
            account_id = data.get('account_id') or data.get('external_id')
            if account_id:
                return str(account_id)
    except: pass
    return "N/A"

def create_acc(region_code):
    password = generate_custom_password()
    data = f"password={password}&client_type=2&source=2&app_id=100067"
    message = data.encode('utf-8')
    signature = hmac.new(key, message, hashlib.sha256).hexdigest()
    
    headers = {
        "User-Agent": "GarenaMSDK/4.0.19P8(ASUS_Z01QD ;Android 12;en;US;)", 
        "Authorization": "Signature " + signature, 
        "Content-Type": "application/x-www-form-urlencoded",
        "Connection": "Keep-Alive"
    }
    
    for _ in range(3):
        try:
            response = requests.post("https://100067.connect.garena.com/oauth/guest/register", headers=headers, data=data, timeout=10, verify=False)
            if response.status_code == 200:
                js = response.json()
                return get_token(js['uid'], password, region_code)
            elif response.status_code == 503:
                time.sleep(1.0)
                continue
        except: time.sleep(0.5)
    return {"status": "Error", "message": "Server Busy"}

def get_token(uid, password, region_code):
    headers = {
        "Content-Type": "application/x-www-form-urlencoded", 
        "User-Agent": "GarenaMSDK/4.0.19P8(ASUS_Z01QD ;Android 12;en;US;)",
        "Connection": "Keep-Alive"
    }
    body = {"uid": uid, "password": password, "response_type": "token", "client_type": "2", "client_secret": key, "client_id": "100067"}
    try:
        response = requests.post("https://100067.connect.garena.com/oauth/guest/token/grant", headers=headers, data=body, timeout=15, verify=False)
        if response.status_code != 200: return {"status": "Error", "message": f"Token Failed"}
        js = response.json()
        result = encode_string(js['open_id'])
        field = codecs.decode(to_unicode_escaped(result['field_14']), 'unicode_escape').encode('latin1')
        return major_register(js['access_token'], js['open_id'], field, uid, password, region_code)
    except Exception as e: return {"status": "Error", "message": f"Token Error: {str(e)}"}

def perform_major_login(uid, password, access_token, open_id, region_code):
    try:
        region_info = REGION_CONFIG.get(region_code, REGION_CONFIG["EU"])
        target_url = region_info.get("login_url", "https://loginbp.ggblueshark.com/MajorLogin")
        
        # Binary payload blob from the advanced script
        payload_parts = [
            b'\x1a\x132025-08-30 05:19:21"\tfree fire(\x01:\x081.114.13B2Android OS 9 / API-28 (PI/rel.cjw.20220518.114133)J\x08HandheldR\nATM MobilsZ\x04WIFI`\xb6\nh\xee\x05r\x03300z\x1fARMv7 VFPv3 NEON VMH | 2400 | 2\x80\x01\xc9\x0f\x8a\x01\x0fAdreno (TM) 640\x92\x01\rOpenGL ES 3.2\x9a\x01+Google|dfa4ab4b-9dc4-454e-8065-e70c733fa53f\xa2\x01\x0e105.235.139.91\xaa\x01\x02',
            region_info.get('language', 'en').encode("ascii"),
            b'\xb2\x01 1d8ec0240ede109973f3321b9354b44d\xba\x01\x014\xc2\x01\x08Handheld\xca\x01\x10Asus ASUS_I005DA\xea\x01@afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390\xf0\x01\x01\xca\x02\nATM Mobils\xd2\x02\x04WIFI\xca\x03 7428b253defc164018c604a1ebbfebdf\xe0\x03\xa8\x81\x02\xe8\x03\xf6\xe5\x01\xf0\x03\xaf\x13\xf8\x03\x84\x07\x80\x04\xe7\xf0\x01\x88\x04\xa8\x81\x02\x90\x04\xe7\xf0\x01\x98\x04\xa8\x81\x02\xc8\x04\x01\xd2\x04=/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/lib/arm\xe0\x04\x01\xea\x04_2087f61c19f57f2af4e7feff0b24d9d9|/data/app/com.dts.freefireth-PdeDnOilCSFn37p1AH_FLg==/base.apk\xf0\x04\x03\xf8\x04\x01\x8a\x05\x0232\x9a\x05\n2019118692\xb2\x05\tOpenGLES2\xb8\x05\xff\x7f\xc0\x05\x04\xe0\x05\xf3F\xea\x05\x07android\xf2\x05pKqsHT5ZLWrYljNb5Vqh//yFRlaPHSO9NWSQsVvOmdhEEn7W+VHNUK+Q+fduA3ptNrGB0Ll0LRz3WW0jOwesLj6aiU7sZ40p8BfUE/FI/jzSTwRe2\xf8\x05\xfb\xe4\x06\x88\x06\x01\x90\x06\x01\x9a\x06\x014\xa2\x06\x014\xb2\x06"GQ@O\x00\x0e^\x00D\x06UA\x0ePM\r\x13hZ\x07T\x06\x0cm\\V\x0ejYV;\x0bU5'
        ]
        
        payload = b''.join(payload_parts)
        
        headers = {
            "Accept-Encoding": "gzip",
            "Authorization": "Bearer",
            "Connection": "Keep-Alive",
            "Content-Type": "application/x-www-form-urlencoded",
            "Expect": "100-continue",
            "Host": target_url.split('/')[2],
            "ReleaseVersion": "OB51",
            "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
            "X-GA": "v1 1",
            "X-Unity-Version": "2018.4.11f1"
        }

        # Replace placeholders with actual token and openid
        data = payload
        data = data.replace(b'afcfbf13334be42036e4f742c80b956344bed760ac91b3aff9b607a610ab4390', access_token.encode())
        data = data.replace(b'1d8ec0240ede109973f3321b9354b44d', open_id.encode())
        
        # Encrypt
        d = encrypt_api(data.hex())
        final_payload = bytes.fromhex(d)

        response = requests.post(target_url, headers=headers, data=final_payload, verify=False, timeout=20)
        
        if response.status_code == 200 and len(response.text) > 10:
            jwt_start = response.text.find("eyJ")
            if jwt_start != -1:
                jwt_token = response.text[jwt_start:]
                second_dot = jwt_token.find(".", jwt_token.find(".") + 1)
                if second_dot != -1:
                    jwt_token = jwt_token[:second_dot + 44]
                    account_id = decode_jwt_token(jwt_token)
                    return account_id
        return "N/A"
    except: return "N/A"

def major_register(access_token, open_id, field, uid, password, region_code):
    region_info = REGION_CONFIG.get(region_code, REGION_CONFIG["EU"])
    target_url = region_info.get("register_url", "https://loginbp.ggblueshark.com/MajorRegister")
    name = generate_random_name()
    headers = {
        "Authorization": "Bearer", "Content-Type": "application/x-www-form-urlencoded", 
        "Host": target_url.split('/')[2], "ReleaseVersion": "OB51",
        "User-Agent": "Dalvik/2.1.0 (Linux; U; Android 9; ASUS_I005DA Build/PI)",
        "X-GA": "v1 1", "X-Unity-Version": "2018.4."
    }
    payload = {1: name, 2: access_token, 3: open_id, 5: 102000007, 6: 4, 7: 1, 13: 1, 14: field, 15: region_info.get('language', 'en'), 16: 1, 17: 1}
    try:
        body = bytes.fromhex(E_AEs(CrEaTe_ProTo(payload).hex()).hex())
        response = requests.post(target_url, headers=headers, data=body, verify=False, timeout=15)
        if response.status_code == 200:
            # Login to get real Account ID
            acc_id = perform_major_login(uid, password, access_token, open_id, region_code)
            
            return {
                "status": "Success", 
                "uid": uid, 
                "password": password, 
                "name": name, 
                "region": region_code, 
                "region_name": region_info['display_name'],
                "open_id": open_id,
                "account_id": acc_id 
            }
        else: return {"status": "Error", "message": f"Reg Failed: {response.status_code}"}
    except Exception as e: return {"status": "Error", "message": f"Major Error: {str(e)}"}

# ================= TELEGRAM BOT LOGIC =================

# --- 1. FORCE SUBSCRIBE CHECKER ---
def check_membership(user_id):
    try:
        # Check membership status
        member = bot.get_chat_member(REQUIRED_CHANNEL, user_id)
        if member.status in ['creator', 'administrator', 'member']:
            return True
    except Exception as e:
        print(f"{Fore.RED}[ERROR] Check Membership Failed: {e}{Style.RESET_ALL}")
        # Return True for testing if bot isn't admin yet, but normally False
        return False 
    return False

@bot.callback_query_handler(func=lambda call: call.data == "verify_join")
def verify_join_callback(call):
    if check_membership(call.from_user.id):
        try:
            bot.delete_message(call.message.chat.id, call.message.message_id)
        except: pass
        bot.answer_callback_query(call.id, "✅ Verified! Welcome.")
        
        msg = call.message
        msg.from_user = call.from_user
        msg.text = "/start"
        send_welcome(msg)
    else:
        bot.answer_callback_query(call.id, "❌ You have not joined yet! Try again.", show_alert=True)

# --- 2. START COMMAND ---
@bot.message_handler(commands=['start'])
def send_welcome(message):
    user_id = str(message.from_user.id)
    
    if not check_membership(user_id):
        markup = types.InlineKeyboardMarkup()
        clean_channel = REQUIRED_CHANNEL.replace('@', '')
        markup.add(types.InlineKeyboardButton("📢 𝐉𝐎𝐈𝐍 𝐂𝐇𝐀𝐍𝐍𝐄𝐋", url=f"https://t.me/{clean_channel}"))
        markup.add(types.InlineKeyboardButton("✅ 𝐕𝐄𝐑𝐈𝐅𝐈𝐄𝐃", callback_data="verify_join"))
        
        bot.send_message(
            message.chat.id, 
            f"👋 **Hello {message.from_user.first_name}!**\n\n⚠️ **Wait! You must join our channel to use this bot.**\n👇 Click below to join and then verify.", 
            reply_markup=markup, 
            parse_mode="Markdown"
        )
        return

    register_user(user_id, message.text.split()[1] if len(message.text.split()) > 1 else None)
    balance = get_user_balance(user_id)
    
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True, row_width=2)
    markup.add(types.KeyboardButton("🎮 𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐀𝐂𝐂"))
    markup.row(types.KeyboardButton("💰 𝐁𝐀𝐋𝐀𝐍𝐂𝐄"), types.KeyboardButton("🎁 𝐑𝐄𝐃𝐄𝐄𝐌 𝐂𝐎𝐃𝐄"))
    markup.row(types.KeyboardButton("👥 𝐑𝐄𝐅𝐄𝐑"), types.KeyboardButton("👤 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐀𝐃𝐌𝐈𝐍"))
    
    bot.send_message(message.chat.id, f"👋 **Hello {message.from_user.first_name}**\n🆔 `{user_id}`\n💰 Balance: {balance}", reply_markup=markup, parse_mode="Markdown")

# ================= ADMIN PANEL =================
@bot.message_handler(commands=['admin'])
def admin_panel(message):
    if message.from_user.id != OWNER_ID: return 
    
    markup = types.InlineKeyboardMarkup(row_width=2)
    markup.add(
        types.InlineKeyboardButton("➕ 𝐂𝐑𝐄𝐀𝐓𝐄 𝐂𝐎𝐃𝐄", callback_data="admin_create_code"),
        types.InlineKeyboardButton("💰 𝐀𝐃𝐃 𝐏𝐎𝐈𝐍𝐓𝐒", callback_data="admin_add_points"),
        types.InlineKeyboardButton("📊 𝐒𝐓𝐀𝐓𝐒", callback_data="admin_stats"),
        types.InlineKeyboardButton("📢 𝐁𝐑𝐎𝐀𝐃𝐂𝐀𝐒𝐓", callback_data="admin_broadcast")
    )
    bot.reply_to(message, f"🔐 **ADMIN PANEL ACCESSED**\nHello Master!", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('admin_'))
def admin_callback(call):
    if call.from_user.id != OWNER_ID: return
    
    if call.data == "admin_stats":
        data = load_data()
        codes = load_codes()
        msg = f"📊 **BOT STATISTICS**\n\n👤 Total Users: {len(data)}\n🎫 Active Codes: {len(codes)}"
        bot.answer_callback_query(call.id)
        bot.send_message(call.message.chat.id, msg, parse_mode="Markdown")
        
    elif call.data == "admin_create_code":
        msg = bot.send_message(call.message.chat.id, "🔡 **Enter Code Details:**\n\nFormat: `NAME AMOUNT LIMIT`\nExample: `SALE500 100 50`\n\n_(This creates code 'SALE500' worth 100 Points for 50 People)_", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_create_code)

    elif call.data == "admin_add_points":
        msg = bot.send_message(call.message.chat.id, "👤 Enter User ID and Points:\nFormat: UserID Points\nExample: 12345678 50")
        bot.register_next_step_handler(msg, process_manual_add)

    elif call.data == "admin_broadcast":
        msg = bot.send_message(call.message.chat.id, "📢 **Send Message to Broadcast:**")
        bot.register_next_step_handler(msg, process_broadcast)

def process_create_code(message):
    try:
        args = message.text.split()
        if len(args) != 3:
            bot.reply_to(message, "❌ Invalid Format.\nUse: `NAME AMOUNT LIMIT`\nExample: `FREE 10 100`", parse_mode="Markdown")
            return
            
        code_name = args[0].upper()
        points = int(args[1])
        limit = int(args[2])
        
        codes = load_codes()
        codes[code_name] = {"points": points, "limit": limit, "users": []}
        save_codes(codes)
        
        bot.reply_to(message, f"✅ **Code Created!**\n\n🎫 Code: `{code_name}`\n💰 Value: {points} Points\n👥 Limit: {limit} Users", parse_mode="Markdown")
    except ValueError:
        bot.reply_to(message, "❌ **Error:** Amount and Limit must be numbers.")
    except Exception as e:
        bot.reply_to(message, f"❌ **Error:** {str(e)}")

def process_manual_add(message):
    try:
        uid, pts = message.text.split()
        add_points(uid, int(pts))
        bot.reply_to(message, f"✅ Added {pts} points to `{uid}`", parse_mode="Markdown")
        bot.send_message(uid, f"💰 Admin added **{pts} Points** to your balance.", parse_mode="Markdown")
    except:
        bot.reply_to(message, "❌ Invalid Format. Use: `UserID Points`")

def process_broadcast(message):
    data = load_data()
    count = 0
    bot.reply_to(message, "📢 Broadcast started...")
    for uid in data:
        try:
            bot.send_message(uid, f"📢 **ANNOUNCEMENT**\n\n{message.text}", parse_mode="Markdown")
            count += 1
            time.sleep(0.05)
        except: pass
    bot.reply_to(message, f"✅ Broadcast sent to {count} users.")

# ================= REDEEM SYSTEM =================
@bot.message_handler(func=lambda message: message.text == "🎁 𝐑𝐄𝐃𝐄𝐄𝐌 𝐂𝐎𝐃𝐄")
def redeem_handler(message):
    msg = bot.reply_to(message, "🎟️ **Send your Redeem Code:**", parse_mode="Markdown")
    bot.register_next_step_handler(msg, process_redeem)

def process_redeem(message):
    code = message.text.strip().upper()
    codes = load_codes()
    user_id = str(message.from_user.id)
    
    if code in codes:
        c_data = codes[code]
        if isinstance(c_data, int):
            add_points(user_id, c_data)
            del codes[code] 
            save_codes(codes)
            bot.reply_to(message, f"✅ **SUCCESS!**\n\n💰 Added: {c_data} Points\n🆕 Balance: {get_user_balance(user_id)}", parse_mode="Markdown")
            return

        if c_data['limit'] <= 0:
            bot.reply_to(message, "❌ **This code has reached its usage limit.**")
            return
            
        if user_id in c_data['users']:
            bot.reply_to(message, "❌ **You have already redeemed this code!**")
            return

        c_data['limit'] -= 1
        c_data['users'].append(user_id)
        codes[code] = c_data
        save_codes(codes)
        
        add_points(user_id, c_data['points'])
        bot.reply_to(message, f"✅ **SUCCESS!**\n\n💰 Added: {c_data['points']} Points\n🆕 Balance: {get_user_balance(user_id)}", parse_mode="Markdown")
    else:
        bot.reply_to(message, "❌ **Invalid or Expired Code.**")

# ================= GENERATION HANDLERS =================
@bot.message_handler(func=lambda message: message.text == "🎮 𝐆𝐄𝐍𝐄𝐑𝐀𝐓𝐄 𝐀𝐂𝐂")
def show_map_handler(message):
    markup = types.InlineKeyboardMarkup(row_width=2)
    btns = [types.InlineKeyboardButton(REGION_CONFIG[r]['display_name'], callback_data=f"gen_{r}") for r in sorted(REGION_CONFIG)]
    markup.add(*btns)
    bot.reply_to(message, f"👇 **Select Region:**", reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('gen_'))
def handle_gen(call):
    region = call.data.split('_')[1]
    
    markup = types.InlineKeyboardMarkup(row_width=1)
    markup.add(
        types.InlineKeyboardButton("👤 1 ID (1 Coin)", callback_data=f"pay_{region}_1_1"),
        types.InlineKeyboardButton("⚡ 10 IDs (5 Coins)", callback_data=f"pay_{region}_10_5"),
        types.InlineKeyboardButton("🔥 20 IDs (10 Coins)", callback_data=f"pay_{region}_20_10"),
        types.InlineKeyboardButton("💎 150 IDs (50 Coins)", callback_data=f"pay_{region}_150_50")
    )
    bot.edit_message_text(f"📦 **Select Package for {region}:**", call.message.chat.id, call.message.message_id, reply_markup=markup, parse_mode="Markdown")

@bot.callback_query_handler(func=lambda call: call.data.startswith('pay_'))
def handle_payment(call):
    _, region, qty, cost = call.data.split('_')
    qty = int(qty)
    cost = int(cost)
    uid = call.from_user.id
    
    if get_user_balance(uid) < cost:
        bot.answer_callback_query(call.id, "❌ Not enough points!", show_alert=True)
        return

    bot.delete_message(call.message.chat.id, call.message.message_id)
    msg = bot.send_message(call.message.chat.id, f"⏳ **Started Generating {qty} Accounts...**\n\n_Please wait, this may take a moment._", parse_mode="Markdown")
    
    # Run bulk generation in background
    threading.Thread(target=process_bulk, args=(call.message.chat.id, uid, msg.message_id, region, qty, cost)).start()

def process_bulk(chat_id, user_id, msg_id, region, qty, cost):
    # Deduct Points
    if not deduct_points(user_id, cost):
        bot.edit_message_text("❌ Transaction Failed.", chat_id, msg_id)
        return
        
    generated_accounts = []
    
    for i in range(qty):
        # Update status every 5 accounts so user knows it's working
        if i > 0 and i % 5 == 0:
            try:
                bot.edit_message_text(f"⏳ Generating... ({i}/{qty})", chat_id, msg_id)
            except: pass
            
        res = create_acc(region)
        if res['status'] == "Success":
            generated_accounts.append(res)
        # Small delay to prevent API flooding/bans
        time.sleep(0.5)

    if not generated_accounts:
        # Refund if ALL failed
        add_points(user_id, cost)
        bot.edit_message_text("❌ Failed to generate accounts. Coins refunded.", chat_id, msg_id)
        return

    # --- FILE CREATION LOGIC ---
    file_content = f"================================\n📦 BULK ORDER: {len(generated_accounts)} Accounts\n🌍 Region: {region}\n📅 Date: {datetime.now()}\n================================\n\n"
    
    for acc in generated_accounts:
        # UPDATED FORMAT with Account ID and Fancy Name
        file_content += f"👤 Name: {acc['name']}\n"
        file_content += f"🆔 UID: {acc['uid']}\n"
        file_content += f"🎮 Account ID: {acc['account_id']}\n"
        file_content += f"🔑 Password: {acc['password']}\n"
        file_content += f"🌍 Region: {region}\n"
        file_content += "--------------------------------\n"
    
    filename = f"JCD_{region}_{user_id}_{int(time.time())}.json"
    
    with open(filename, "w", encoding="utf-8") as f:
        f.write(file_content)
        
    # Send file
    with open(filename, "rb") as f:
        bot.send_document(chat_id, f, caption=f"✅ **Success!**\n\n📦 Generated: {len(generated_accounts)}/{qty}\n💰 Cost: {cost} Coins", parse_mode="Markdown")
    
    # Cleanup
    os.remove(filename)
    try:
        bot.delete_message(chat_id, msg_id)
    except: pass

@bot.message_handler(func=lambda m: True)
def handle_text(m):
    if m.text == "💰 𝐁𝐀𝐋𝐀𝐍𝐂𝐄": bot.reply_to(m, f"💰 Balance: {get_user_balance(m.from_user.id)}")
    elif m.text == "👥 𝐑𝐄𝐅𝐄𝐑": bot.reply_to(m, f"🔗 Link: https://t.me/{bot.get_me().username}?start={m.from_user.id}\n🎁 Reward: +{POINTS_PER_INVITE}")
    elif m.text == "👤 𝐂𝐎𝐍𝐓𝐀𝐂𝐓 𝐀𝐃𝐌𝐈𝐍": bot.reply_to(m, f"👤 Owner: https://t.me/{OWNER_USERNAME}")

# --- STARTUP ---
print(f"{Fore.GREEN}==========================================")
print(f"✅ Bot Started Successfully!")
print(f"👤 Owner ID: {OWNER_ID}")
print(f"📢 Force Subscribe Channel: {REQUIRED_CHANNEL}")
print(f"=========================================={Style.RESET_ALL}")

bot.infinity_polling()
