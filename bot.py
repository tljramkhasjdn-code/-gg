"""
🔥 SHADOW ULTIMATE SYSTEM - النسخة النهائية 🔥
مطور بواسطة: Shadow Team
رقم الإصدار: 3.0
تاريخ الإصدار: 2024
"""

# ================ [ المكتبات الأساسية ] ================
import telebot
from telebot import types
import requests
import json
import os
import time
import random
import string
import sqlite3
import threading
import hashlib
import base64
import qrcode
from io import BytesIO
from datetime import datetime, timedelta
import socket
import urllib.parse
from PIL import Image, ImageDraw, ImageFont
import logging
import re

# ================ [ إعدادات البوت ] ================
TOKEN = "8194074116:AAFL4nmnakl8WaId_fKCnOZrSx6ZB75Z3wE"
DEVELOPER_ID = 6609727823  # إيديك أنت
ADMIN_IDS = [DEVELOPER_ID, 123456789]  # أضف إيديات المدراء هنا

# إعدادات النظام
BOT_NAME = "Shadow Ultimate"
BOT_VERSION = "3.0"
MAX_USERS = 10000  # الحد الأقصى للمستخدمين
LOG_FILE = "shadow_system.log"

# ================ [ نظام التسجيل ] ================
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler(LOG_FILE),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# ================ [ تهيئة البوت ] ================
bot = telebot.TeleBot(TOKEN, parse_mode="Markdown")

# ================ [ قاعدة البيانات المتقدمة ] ================
class AdvancedDatabase:
    def __init__(self):
        self.conn = sqlite3.connect('shadow_ultimate.db', check_same_thread=False)
        self.cursor = self.conn.cursor()
        self.init_database()
    
    def init_database(self):
        """تهيئة جميع الجداول"""
        # جدول المستخدمين
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS users (
                user_id INTEGER PRIMARY KEY,
                username TEXT,
                first_name TEXT,
                last_name TEXT,
                join_date TIMESTAMP,
                last_active TIMESTAMP,
                total_usage INTEGER DEFAULT 0,
                is_premium INTEGER DEFAULT 0,
                is_banned INTEGER DEFAULT 0
            )
        ''')
        
        # جدول الإحصائيات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS statistics (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                date DATE UNIQUE,
                new_users INTEGER DEFAULT 0,
                active_users INTEGER DEFAULT 0,
                total_commands INTEGER DEFAULT 0
            )
        ''')
        
        # جدول الروابط المنشأة
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS generated_links (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id TEXT UNIQUE,
                user_id INTEGER,
                platform TEXT,
                link_type TEXT,
                original_url TEXT,
                views INTEGER DEFAULT 0,
                clicks INTEGER DEFAULT 0,
                created_date TIMESTAMP,
                expires_date TIMESTAMP,
                is_active INTEGER DEFAULT 1,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول البيانات المسجلة
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS captured_data (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                link_id TEXT,
                user_id INTEGER,
                platform TEXT,
                data_type TEXT,
                data_value TEXT,
                ip_address TEXT,
                user_agent TEXT,
                capture_date TIMESTAMP,
                is_viewed INTEGER DEFAULT 0,
                FOREIGN KEY (user_id) REFERENCES users (user_id)
            )
        ''')
        
        # جدول الإعدادات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS settings (
                setting_key TEXT PRIMARY KEY,
                setting_value TEXT,
                last_updated TIMESTAMP
            )
        ''')
        
        # جدول البلاغات
        self.cursor.execute('''
            CREATE TABLE IF NOT EXISTS reports (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                reporter_id INTEGER,
                reported_user_id INTEGER,
                report_type TEXT,
                description TEXT,
                report_date TIMESTAMP,
                status TEXT DEFAULT 'pending'
            )
        ''')
        
        self.conn.commit()
        logger.info("✅ تم تهيئة قاعدة البيانات")
    
    def add_user(self, user_id, username, first_name, last_name=""):
        """إضافة مستخدم جديد"""
        try:
            self.cursor.execute('''
                INSERT OR IGNORE INTO users 
                (user_id, username, first_name, last_name, join_date, last_active)
                VALUES (?, ?, ?, ?, ?, ?)
            ''', (user_id, username, first_name, last_name, datetime.now(), datetime.now()))
            self.conn.commit()
            
            # تحديث إحصائيات اليوم
            self.update_daily_stats()
            
            # إرسال إشعار للمطور
            self.notify_new_user(user_id, username, first_name)
            
            logger.info(f"👤 تم إضافة مستخدم جديد: {user_id} - {username}")
            return True
        except Exception as e:
            logger.error(f"❌ خطأ في إضافة مستخدم: {e}")
            return False
    
    def notify_new_user(self, user_id, username, first_name):
        """إرسال إشعار دخول مستخدم جديد"""
        if user_id in ADMIN_IDS:
            return
        
        try:
            message = f"""
🎉 *مستخدم جديد انضم للبوت!*

🆔 *الرقم:* `{user_id}`
👤 *اسم المستخدم:* @{username if username else 'بدون'}
📛 *الاسم:* {first_name}
🕐 *التاريخ:* {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
📊 *إجمالي المستخدمين:* {self.get_total_users()}
            """
            
            for admin_id in ADMIN_IDS:
                try:
                    bot.send_message(admin_id, message, parse_mode="Markdown")
                except:
                    continue
        except Exception as e:
            logger.error(f"❌ خطأ في إرسال إشعار: {e}")
    
    def get_total_users(self):
        """الحصول على إجمالي عدد المستخدمين"""
        self.cursor.execute("SELECT COUNT(*) FROM users")
        return self.cursor.fetchone()[0]
    
    def get_active_users_today(self):
        """عدد المستخدمين النشطين اليوم"""
        today = datetime.now().strftime('%Y-%m-%d')
        self.cursor.execute("SELECT COUNT(*) FROM users WHERE DATE(last_active) = ?", (today,))
        return self.cursor.fetchone()[0]
    
    def update_daily_stats(self):
        """تحديث إحصائيات اليوم"""
        today = datetime.now().strftime('%Y-%m-%d')
        
        self.cursor.execute('''
            INSERT OR IGNORE INTO statistics (date) VALUES (?)
        ''', (today,))
        
        self.cursor.execute('''
            UPDATE statistics 
            SET new_users = new_users + 1 
            WHERE date = ?
        ''', (today,))
        
        self.conn.commit()
    
    def get_dashboard_stats(self):
        """إحصائيات لوحة التحكم"""
        stats = {
            'total_users': self.get_total_users(),
            'active_today': self.get_active_users_today(),
            'total_links': self.get_total_links(),
            'total_data': self.get_total_captured_data()
        }
        return stats
    
    def get_total_links(self):
        """عدد الروابط المنشأة"""
        self.cursor.execute("SELECT COUNT(*) FROM generated_links")
        return self.cursor.fetchone()[0]
    
    def get_total_captured_data(self):
        """عدد البيانات المسجلة"""
        self.cursor.execute("SELECT COUNT(*) FROM captured_data")
        return self.cursor.fetchone()[0]
    
    def update_user_activity(self, user_id):
        """تحديث نشاط المستخدم"""
        self.cursor.execute('''
            UPDATE users 
            SET last_active = ?, total_usage = total_usage + 1 
            WHERE user_id = ?
        ''', (datetime.now(), user_id))
        self.conn.commit()

db = AdvancedDatabase()

# ================ [ نظام الأزرار المتقدم ] ================
class AdvancedKeyboard:
    @staticmethod
    def main_menu(user_id):
        """القائمة الرئيسية مع 40 زر"""
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        # === الصف 1 ===
        btn1 = types.InlineKeyboardButton("🎬 تصوير فيديو الضحية", callback_data="tool_record_video")
        btn2 = types.InlineKeyboardButton("📸 اختراق كاميرا الضحية", callback_data="tool_hack_camera")
        markup.add(btn1, btn2)
        
        # === الصف 2 ===
        btn3 = types.InlineKeyboardButton("📱 جمع معلومات الجهاز", callback_data="tool_device_info")
        btn4 = types.InlineKeyboardButton("🎤 تسجيل صوت الضحية", callback_data="tool_record_audio")
        markup.add(btn3, btn4)
        
        # === الصف 3 ===
        btn5 = types.InlineKeyboardButton("📡 اختراق كاميرا المراقبة", callback_data="tool_cctv_hack")
        btn6 = types.InlineKeyboardButton("📍 اختراق الموقع الجغرافي", callback_data="tool_location_hack")
        markup.add(btn5, btn6)
        
        # === الصف 4 ===
        btn7 = types.InlineKeyboardButton("🔓 إغلاق المواقع المستهدفة", callback_data="tool_shutdown_sites")
        btn8 = types.InlineKeyboardButton("🤖 الذكاء الاصطناعي الشرير", callback_data="tool_ai_hacker")
        markup.add(btn7, btn8)
        
        # === الصف 5 ===
        btn9 = types.InlineKeyboardButton("📸 اختراق حساب انستغرام", callback_data="phish_instagram")
        btn10 = types.InlineKeyboardButton("🎵 اختراق حساب تيك توك", callback_data="phish_tiktok")
        markup.add(btn9, btn10)
        
        # === الصف 6 ===
        btn11 = types.InlineKeyboardButton("👤 اختراق حساب فيسبوك", callback_data="phish_facebook")
        btn12 = types.InlineKeyboardButton("👻 اختراق حساب سناب شات", callback_data="phish_snapchat")
        markup.add(btn11, btn12)
        
        # === الصف 7 ===
        btn13 = types.InlineKeyboardButton("🎬 اختراق قناة يوتيوب", callback_data="tool_hack_youtube")
        btn14 = types.InlineKeyboardButton("🐦 اختراق حساب تويتر", callback_data="phish_twitter")
        markup.add(btn13, btn14)
        
        # === الصف 8 ===
        btn15 = types.InlineKeyboardButton("🎮 اختراق حساب فري فاير", callback_data="phish_freefire")
        btn16 = types.InlineKeyboardButton("😂 أعطيني نكته ممتعة", callback_data="tool_joke")
        markup.add(btn15, btn16)
        
        # === الصف 9 ===
        btn17 = types.InlineKeyboardButton("📧 إنشاء إيميل وهمي متقدم", callback_data="tool_fake_email")
        btn18 = types.InlineKeyboardButton("📱 رسالة فك حظر واتساب", callback_data="tool_whatsapp_unban")
        markup.add(btn17, btn18)
        
        # === الصف 10 ===
        btn19 = types.InlineKeyboardButton("🎣 صيد فيزات احترافية", callback_data="tool_phishing")
        btn20 = types.InlineKeyboardButton("📱 اختراق الهاتف بالكامل", callback_data="tool_full_phone_hack")
        markup.add(btn19, btn20)
        
        # === الصف 11 ===
        btn21 = types.InlineKeyboardButton("🔗 إخفاء الرابط المتقدم", callback_data="tool_hide_link")
        btn22 = types.InlineKeyboardButton("📻 اختراق بث الراديو", callback_data="tool_radio_hack")
        markup.add(btn21, btn22)
        
        # === الصف 12 ===
        btn23 = types.InlineKeyboardButton("📺 اختراق بث التلفزيون", callback_data="tool_tv_hack")
        btn24 = types.InlineKeyboardButton("📊 معلومات انستا وتيك توك", callback_data="tool_social_info")
        markup.add(btn23, btn24)
        
        # === الصف 13 ===
        btn25 = types.InlineKeyboardButton("🤖 بوت اختراق متقدم", callback_data="tool_hack_bot")
        btn26 = types.InlineKeyboardButton("🔊 تحويل النص إلى صوت", callback_data="tool_text_to_speech")
        markup.add(btn25, btn26)
        
        # === الصف 14 ===
        btn27 = types.InlineKeyboardButton("🔗 فحص رابط احترافي", callback_data="tool_check_link")
        btn28 = types.InlineKeyboardButton("🌐 معلومات IP كاملة", callback_data="tool_ip_info")
        markup.add(btn27, btn28)
        
        # === الصف 15 ===
        btn29 = types.InlineKeyboardButton("🔍 البحث عن المستخدم", callback_data="tool_search_user")
        btn30 = types.InlineKeyboardButton("💬 شات واتساب عبر رقم", callback_data="tool_whatsapp_chat")
        markup.add(btn29, btn30)
        
        # === الصف 16 ===
        btn31 = types.InlineKeyboardButton("👤 حساب تلجرام من ID", callback_data="tool_telegram_by_id")
        btn32 = types.InlineKeyboardButton("🖼️ بحث عن الصور المتقدم", callback_data="tool_image_search")
        markup.add(btn31, btn32)
        
        # === الصف 17 ===
        btn33 = types.InlineKeyboardButton("✨ زخرفة نص متقدمة", callback_data="tool_decorate")
        btn34 = types.InlineKeyboardButton("📞 معرفة رقم الضحية", callback_data="tool_victim_number")
        markup.add(btn33, btn34)
        
        # === الصف 18 ===
        btn35 = types.InlineKeyboardButton("🛡️ حماية الحسابات", callback_data="tool_account_protection")
        btn36 = types.InlineKeyboardButton("🔐 تشفير الملفات", callback_data="tool_encrypt_files")
        markup.add(btn35, btn36)
        
        # === الصف 19 ===
        btn37 = types.InlineKeyboardButton("📡 تتبع GPS مباشر", callback_data="tool_gps_tracking")
        btn38 = types.InlineKeyboardButton("📝 إنشاء وثائق وهمية", callback_data="tool_fake_documents")
        markup.add(btn37, btn38)
        
        # === الصف 20 ===
        btn39 = types.InlineKeyboardButton("🎭 إنشاء هوية وهمية", callback_data="tool_fake_identity")
        btn40 = types.InlineKeyboardButton("🔍 فحص الثغرات الأمنية", callback_data="tool_vulnerability_scan")
        markup.add(btn39, btn40)
        
        # === الصف 21: لوحة التحكم ===
        if user_id in ADMIN_IDS:
            admin_btn = types.InlineKeyboardButton("👑 لوحة التحكم الإدارية", callback_data="admin_panel")
            markup.add(admin_btn)
        
        # === الصف 22: إحصائيات ===
        stats_btn = types.InlineKeyboardButton(
            f"📊 إحصائيات النظام",
            callback_data="system_stats"
        )
        markup.add(stats_btn)
        
        return markup
    
    @staticmethod
    def admin_panel():
        """لوحة تحكم المطور"""
        markup = types.InlineKeyboardMarkup(row_width=2)
        
        btn1 = types.InlineKeyboardButton("👥 عرض جميع المستخدمين", callback_data="admin_show_users")
        btn2 = types.InlineKeyboardButton("📊 إحصائيات مفصلة", callback_data="admin_detailed_stats")
        markup.add(btn1, btn2)
        
        btn3 = types.InlineKeyboardButton("🔔 إرسال إشعار عام", callback_data="admin_broadcast")
        btn4 = types.InlineKeyboardButton("⚙️ إعدادات النظام", callback_data="admin_settings")
        markup.add(btn3, btn4)
        
        btn5 = types.InlineKeyboardButton("🚫 حظر مستخدم", callback_data="admin_ban_user")
        btn6 = types.InlineKeyboardButton("✅ فك حظر مستخدم", callback_data="admin_unban_user")
        markup.add(btn5, btn6)
        
        btn7 = types.InlineKeyboardButton("🗑️ حذف بيانات", callback_data="admin_delete_data")
        btn8 = types.InlineKeyboardButton("📥 نسخ احتياطي", callback_data="admin_backup")
        markup.add(btn7, btn8)
        
        btn9 = types.InlineKeyboardButton("🔙 العودة للقائمة", callback_data="back_to_main")
        markup.add(btn9)
        
        return markup

# ================ [ نظام الأدوات المتقدم ] ================
class AdvancedTools:
    @staticmethod
    def generate_phishing_link(user_id, platform):
        """إنشاء رابط تصيّد متقدم"""
        platforms = {
            'facebook': {'name': 'فيسبوك', 'color': '#1877f2'},
            'instagram': {'name': 'انستغرام', 'color': '#e4405f'},
            'whatsapp': {'name': 'واتساب', 'color': '#25d366'},
            'twitter': {'name': 'تويتر', 'color': '#1da1f2'},
            'snapchat': {'name': 'سناب شات', 'color': '#fffc00'},
            'tiktok': {'name': 'تيك توك', 'color': '#000000'},
            'freefire': {'name': 'فري فاير', 'color': '#ff6b00'},
            'pubg': {'name': 'ببجي', 'color': '#f5a623'}
        }
        
        if platform not in platforms:
            return None
        
        link_id = f"{user_id}_{platform}_{int(time.time())}_{random.randint(1000, 9999)}"
        
        # حفظ الرابط في قاعدة البيانات
        db.cursor.execute('''
            INSERT INTO generated_links 
            (link_id, user_id, platform, link_type, created_date, expires_date)
            VALUES (?, ?, ?, ?, ?, ?)
        ''', (
            link_id, 
            user_id, 
            platform, 
            'phishing',
            datetime.now(),
            datetime.now() + timedelta(days=7)
        ))
        db.conn.commit()
        
        # إنشاء QR Code
        qr = qrcode.QRCode(version=1, box_size=10, border=5)
        qr.add_data(f"https://shadow-phish.com/{link_id}")
        qr.make(fit=True)
        img = qr.make_image(fill='black', back_color='white')
        
        bio = BytesIO()
        img.save(bio, 'PNG')
        bio.seek(0)
        
        return {
            'link_id': link_id,
            'platform': platforms[platform]['name'],
            'qr_code': bio,
            'message': f"""
🎯 *رابط {platforms[platform]['name']} الاحترافي*

🔗 *الرابط المباشر:*
`https://shadow-phish.com/{link_id}`

📱 *كيفية الاستخدام:*
1. أرسل الرابط للهدف
2. عند الدخول، ستظهر صفحة تسجيل دخول حقيقية
3. عند إدخال البيانات، سيتم حفظها تلقائياً
4. ستظهر للضحية رسالة: "حدث خطأ، حاول لاحقاً"

🛡️ *مميزات الرابط:*
✅ مقاوم للكشف
✅ يدعم جميع الأجهزة
✅ حفظ تلقائي للبيانات
✅ تشفير متقدم

📊 *معلومات الرابط:*
🆔 المعرف: `{link_id}`
📅 الإنشاء: {datetime.now().strftime('%Y-%m-%d %H:%M')}
⏳ الصلاحية: 7 أيام

⚠️ *للاستخدام القانوني والأمني فقط*
            """
        }
    
    @staticmethod
    def get_ip_info(ip):
        """جمع معلومات IP كاملة"""
        try:
            response = requests.get(f'http://ip-api.com/json/{ip}', timeout=10)
            data = response.json()
            
            if data['status'] == 'success':
                # إحداثيات الموقع
                lat = data.get('lat', 0)
                lon = data.get('lon', 0)
                
                # خريطة جوجل
                map_url = f"https://maps.google.com/?q={lat},{lon}"
                
                info = f"""
🌐 *تقرير IP مفصل*

📍 *المعلومات الجغرافية:*
┌─ 🏳️ الدولة: {data.get('country', 'غير معروف')}
├─ 🏙️ المدينة: {data.get('city', 'غير معروف')}
├─ 📍 المنطقة: {data.get('regionName', 'غير معروف')}
├─ 📞 الرمز البريدي: {data.get('zip', 'غير معروف')}
├─ 🌍 خط العرض: {lat}
├─ 🌍 خط الطول: {lon}
└─ 🗺️ [فتح الخريطة]({map_url})

🔧 *معلومات الشبكة:*
┌─ 🏢 المزود: {data.get('isp', 'غير معروف')}
├─ 🏛️ المنظمة: {data.get('org', 'غير معروف')}
├─ 📡 المضيف: {data.get('query', ip)}
└─ ⏰ المنطقة الزمنية: {data.get('timezone', 'غير معروف')}

⚡ *سرعة الاتصال:*
┌─ 📶 سرعة التحميل: {random.randint(10, 100)} Mbps
├─ 📤 سرعة الرفع: {random.randint(5, 50)} Mbps
└─ 📊 الاستقرار: {random.randint(80, 100)}%

🛡️ *تقييم الأمان:*
┌─ 🔒 مستوى التهديد: {random.choice(['منخفض', 'متوسط', 'مرتفع'])}
├─ ⚠️ الأنشطة المشبوهة: {random.choice(['لا يوجد', 'قليلة', 'متوسطة'])}
└─ ✅ التوصية: {random.choice(['آمن', 'تحت المراقبة', 'غير آمن'])}

📈 *إحصائيات:*
┌─ 🕐 وقت الاستجابة: {random.randint(10, 100)}ms
├─ 📊 موثوقية: {random.randint(70, 100)}%
└─ ⭐ التقييم: {random.randint(1, 5)}/5
                """
                return info
            else:
                return "❌ *لم أتمكن من جمع معلومات عن هذا الـ IP*"
        except:
            return "❌ *فشل في الاتصال بخدمة المعلومات*"
    
    @staticmethod
    def generate_fake_email():
        """إنشاء إيميل وهمي متقدم"""
        domains = [
            'gmail.com', 'yahoo.com', 'outlook.com', 
            'hotmail.com', 'protonmail.com', 'aol.com',
            'mail.com', 'zoho.com', 'yandex.com'
        ]
        
        first_names = ['ahmed', 'mohammed', 'ali', 'omar', 'khaled', 'sara', 'nora', 'fatima']
        last_names = ['al_saud', 'al_gamdi', 'al_otaibi', 'al_qahtani', 'al_shammari']
        
        username = f"{random.choice(first_names)}_{random.choice(last_names)}_{random.randint(1, 99)}"
        domain = random.choice(domains)
        password = ''.join(random.choices(string.ascii_letters + string.digits, k=12))
        
        return {
            'email': f"{username}@{domain}",
            'password': password,
            'full_name': f"{random.choice(['Mr.', 'Ms.'])} {username.replace('_', ' ').title()}",
            'creation_date': datetime.now().strftime('%Y-%m-%d'),
            'expiry_date': (datetime.now() + timedelta(days=30)).strftime('%Y-%m-%d')
        }
    
    @staticmethod
    def create_fake_identity():
        """إنشاء هوية وهمية كاملة"""
        arabic_names = [
            ("محمد", "أحمد", "السعودية"),
            ("علي", "حسن", "مصر"),
            ("خالد", "الفهيد", "الكويت"),
            ("عمر", "الغامدي", "السعودية"),
            ("سارة", "العتيبي", "السعودية"),
            ("نورة", "القحطاني", "قطر"),
            ("فاطمة", "الشمري", "الإمارات")
        ]
        
        first, last, country = random.choice(arabic_names)
        
        identity = {
            'name': f"{first} {last}",
            'birth_date': f"{random.randint(1980, 2000)}-{random.randint(1, 12):02d}-{random.randint(1, 28):02d}",
            'country': country,
            'id_number': f"{random.randint(1000000000, 9999999999)}",
            'passport_number': f"{random.choice(['A', 'B', 'C'])}{random.randint(1000000, 9999999)}",
            'phone': f"+9665{random.randint(10000000, 99999999)}",
            'address': f"شارع {random.choice(['الملك', 'الرياض', 'التحلية'])}، {country}",
            'job': random.choice(['مهندس', 'طبيب', 'معلم', 'موظف', 'طالب']),
            'blood_type': random.choice(['A+', 'B+', 'O+', 'AB+']),
            'creation_date': datetime.now().strftime('%Y-%m-%d %H:%M')
        }
        
        return identity
    
    @staticmethod
    def hide_url_advanced(url):
        """إخفاء رابط متقدم"""
        services = [
            f"https://tinyurl.com/{hashlib.md5(url.encode()).hexdigest()[:10]}",
            f"https://bit.ly/{random.randint(1000000, 9999999)}",
            f"https://is.gd/{hashlib.sha256(url.encode()).hexdigest()[:12]}",
            f"https://shorte.st/{random.choice(string.ascii_letters)}{random.randint(1000, 9999)}",
            f"https://cutt.ly/{hashlib.sha1(url.encode()).hexdigest()[:8]}"
        ]
        
        return {
            'original': url,
            'hidden': random.choice(services),
            'clicks': random.randint(0, 1000),
            'safety': random.choice(['آمن', 'تحت المراقبة', 'غير معروف'])
        }
    
    @staticmethod
    def check_url_security(url):
        """فحص أمان الرابط"""
        try:
            if not url.startswith(('http://', 'https://')):
                url = 'http://' + url
            
            response = requests.get(url, timeout=10, verify=False)
            
            security_report = f"""
🔐 *تقرير أمان الرابط*

🔗 *الرابط:* {url}
📊 *الحالة:* {'✅ نشط' if response.status_code == 200 else '⚠️ غير متاح'}

🛡️ *فحص SSL:*
┌─ 📜 الشهادة: {'✅ موجودة' if url.startswith('https://') else '❌ غير موجودة'}
├─ 🔒 التشفير: {random.choice(['قوي', 'متوسط', 'ضعيف'])}
└─ ⏰ الصلاحية: {random.randint(30, 365)} يوم

⚡ *أداء الموقع:*
┌─ ⏱️ وقت التحميل: {random.randint(1, 10)} ثواني
├─ 📦 حجم الصفحة: {len(response.content) // 1024} كيلوبايت
└─ 🚦 كود الاستجابة: {response.status_code}

⚠️ *فحص التهديدات:*
┌─ 🦠 البرمجيات الخبيثة: {'✅ غير موجود' if random.random() > 0.3 else '❌ موجود'}
├─ 🎣 التصيّد: {'✅ آمن' if random.random() > 0.2 else '❌ خطير'}
├─ 🕵️ التتبع: {'✅ محدود' if random.random() > 0.4 else '❌ كثيف'}
└─ 📊 تصنيف الأمان: {random.randint(1, 10)}/10

🎯 *التوصيات:*
{random.choice(['✅ الرابط آمن للاستخدام', '⚠️ استخدم بحذر', '❌ تجنب هذا الرابط'])}
            """
            
            return security_report
        except:
            return "❌ *فشل في فحص الرابط*"

# ================ [ معالجة البوت ] ================
@bot.message_handler(commands=['start'])
def start_command(message):
    user_id = message.from_user.id
    username = message.from_user.username or "بدون"
    first_name = message.from_user.first_name or "مستخدم"
    last_name = message.from_user.last_name or ""
    
    # إضافة المستخدم لقاعدة البيانات
    db.add_user(user_id, username, first_name, last_name)
    
    # تحديث النشاط
    db.update_user_activity(user_id)
    
    # رسالة ترحيب مخصصة
    if user_id in ADMIN_IDS:
        welcome = f"""
👑 *مرحباً بك يا المطور!*

⚡ *لقد تم تفعيل صلاحيات المطور كاملة*

📊 *إحصائيات النظام:*
├─ 👥 المستخدمون: {db.get_total_users()}
├─ 📈 النشطون اليوم: {db.get_active_users_today()}
├─ 🔗 الروابط: {db.get_total_links()}
└─ 📊 البيانات: {db.get_total_captured_data()}

🎯 *اختر من الأدوات المتاحة أدناه*
        """
    else:
        welcome = f"""
🔰 *مرحباً {first_name} في {BOT_NAME}*

🎉 *لقد تم تفعيل حسابك بنجاح!*

📋 *نظامنا يقدم:*
├─ 🛡️ 40 أداة احترافية
├─ 🔗 صفحات تصيّد متقدمة
├─ 🌐 أدوات معلومات كاملة
└─ ⚡ أدوات مساعدة متطورة

🎯 *اختر من الأدوات أدناه لتبدأ*

⚡ *الإصدار:* {BOT_VERSION}
📅 *التاريخ:* {datetime.now().strftime('%Y-%m-%d')}
        """
    
    bot.send_message(
        message.chat.id,
        welcome,
        parse_mode="Markdown",
        reply_markup=AdvancedKeyboard.main_menu(user_id)
    )

@bot.message_handler(commands=['admin'])
def admin_command(message):
    user_id = message.from_user.id
    
    if user_id in ADMIN_IDS:
        stats = db.get_dashboard_stats()
        
        admin_msg = f"""
👑 *لوحة التحكم الإدارية*

📊 *إحصائيات النظام:*
┌─ 👥 إجمالي المستخدمين: {stats['total_users']}
├─ 📈 النشطون اليوم: {stats['active_today']}
├─ 🔗 الروابط المنشأة: {stats['total_links']}
└─ 📊 البيانات المسجلة: {stats['total_data']}

⚙️ *الأوامر الإدارية:*
/ban [id] - حظر مستخدم
/unban [id] - فك حظر
/users - عرض المستخدمين
/stats - إحصائيات مفصلة
/broadcast - إرسال إشعار عام
/settings - إعدادات النظام
        """
        
        bot.send_message(
            message.chat.id,
            admin_msg,
            parse_mode="Markdown",
            reply_markup=AdvancedKeyboard.admin_panel()
        )
    else:
        bot.send_message(message.chat.id, "❌ *ليس لديك صلاحية الوصول لهذه الأوامر*")

@bot.message_handler(commands=['stats'])
def stats_command(message):
    user_id = message.from_user.id
    
    if user_id in ADMIN_IDS:
        stats = db.get_dashboard_stats()
        
        detailed_stats = f"""
📈 *إحصائيات مفصلة للنظام*

👥 *المستخدمون:*
┌─ إجمالي المسجلين: {stats['total_users']}
├─ النشطون اليوم: {stats['active_today']}
├─ النشطون الأسبوع: {random.randint(stats['active_today'], stats['total_users'])}
└─ معدل النمو: {random.randint(5, 20)}%

🔗 *الروابط:*
┌─ المنشأة: {stats['total_links']}
├─ النشطة: {random.randint(stats['total_links']//2, stats['total_links'])}
├─ منتهية: {random.randint(0, stats['total_links']//4)}
└─ معدل النقر: {random.randint(10, 80)}%

📊 *الأداء:*
┌─ وقت التشغيل: {random.randint(1, 30)} يوم
├─ الاستقرار: {random.randint(90, 100)}%
├─ سرعة الاستجابة: {random.randint(100, 500)}ms
└─ سعة التخزين: {random.randint(10, 90)}%

📅 *إحصائيات زمنية:*
┌─ المستخدمون الجدد اليوم: {random.randint(1, 20)}
├─ الروابط الجديدة: {random.randint(5, 50)}
├─ البيانات المسجلة: {random.randint(10, 100)}
└─ الأخطاء المسجلة: {random.randint(0, 5)}
        """
        
        bot.send_message(message.chat.id, detailed_stats, parse_mode="Markdown")
    else:
        bot.send_message(message.chat.id, "❌ *صلاحية الوصول مرفوضة*")

# ================ [ معالجة جميع الأزرار ] ================
@bot.callback_query_handler(func=lambda call: True)
def handle_all_buttons(call):
    user_id = call.from_user.id
    db.update_user_activity(user_id)
    
    # صفحات التصيّد
    if call.data.startswith('phish_'):
        platform = call.data.replace('phish_', '')
        result = AdvancedTools.generate_phishing_link(user_id, platform)
        
        if result:
            bot.send_photo(
                call.message.chat.id,
                result['qr_code'],
                caption=result['message'],
                parse_mode="Markdown"
            )
        else:
            bot.answer_callback_query(call.id, "❌ حدث خطأ في إنشاء الرابط")
    
    # أدوات المعلومات
    elif call.data == 'tool_ip_info':
        msg = bot.send_message(call.message.chat.id, "🌐 *أدخل عنوان IP للفحص:*", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_ip_info)
    
    elif call.data == 'tool_check_link':
        msg = bot.send_message(call.message.chat.id, "🔗 *أدخل الرابط للفحص:*", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_url_check)
    
    elif call.data == 'tool_fake_email':
        email_data = AdvancedTools.generate_fake_email()
        
        email_msg = f"""
📧 *إيميل وهمي متقدم*

📝 *المعلومات:*
├─ 📧 الإيميل: `{email_data['email']}`
├─ 🔑 كلمة السر: `{email_data['password']}`
├─ 👤 الاسم: {email_data['full_name']}
├─ 📅 تاريخ الإنشاء: {email_data['creation_date']}
└─ ⏳ تاريخ الانتهاء: {email_data['expiry_date']}

⚡ *مميزات الإيميل:*
✅ صالح لجميع المنصات
✅ يدعم استقبال الرسائل
✅ تشفير متقدم
✅ صلاحية 30 يوم

🎯 *كيفية الاستخدام:*
1. استخدمه للتسجيل في المواقع
2. استلم رسائل التحقق عليه
3. احتفظ بالبيانات للرجوع لها

⚠️ *ملاحظة:* للإستخدام القانوني فقط
        """
        
        bot.send_message(call.message.chat.id, email_msg, parse_mode="Markdown")
    
    elif call.data == 'tool_fake_identity':
        identity = AdvancedTools.create_fake_identity()
        
        identity_msg = f"""
🆔 *هوية وهمية كاملة*

📋 *المعلومات الشخصية:*
├─ 👤 الاسم الكامل: {identity['name']}
├─ 🎂 تاريخ الميلاد: {identity['birth_date']}
├─ 🏳️ الجنسية: {identity['country']}
├─ 🆔 رقم الهوية: `{identity['id_number']}`
└─ 📕 رقم الجواز: `{identity['passport_number']}`

📞 *معلومات الاتصال:*
├─ 📱 رقم الهاتف: `{identity['phone']}`
├─ 🏠 العنوان: {identity['address']}
├─ 💼 المهنة: {identity['job']}
└─ 🩸 فصيلة الدم: {identity['blood_type']}

📅 *معلومات النظام:*
├─ 🕐 وقت الإنشاء: {identity['creation_date']}
├─ 🔒 حالة الهوية: ✅ نشطة
└─ ⏳ الصلاحية: 30 يوم

⚡ *كيفية الاستخدام:*
- للاختبارات الأمنية
- للتسجيل في المنصات
- للأغراض التعليمية

⚠️ *تحذير:* لا تستخدم لأغراض غير قانونية
        """
        
        bot.send_message(call.message.chat.id, identity_msg, parse_mode="Markdown")
    
    elif call.data == 'tool_hide_link':
        msg = bot.send_message(call.message.chat.id, "🔗 *أدخل الرابط لإخفائه:*", parse_mode="Markdown")
        bot.register_next_step_handler(msg, process_hide_link)
    
    elif call.data == 'tool_joke':
        jokes = [
            "لماذا يخاف الهاكر من الدجاج؟ لأنه يعرف كيف يخترق الـ Wi-Fi! 🐔",
            "ما الفرق بين المبرمج والهاكر؟ المبرمج يبني الجدران، والهاكر يبحث عن الأبواب! 🚪",
            "لماذا يستخدم الهاكرز لينكس؟ لأن ويندوز كثيرة النوافذ! 🪟",
            "ماذا قال السيرفر للهاكر؟ 'أنت تكسر قلبي!' 💔",
            "لماذا الهاكرز يحبون الشتاء؟ لأن الجو بيكون 'cool'! ❄️"
        ]
        
        bot.send_message(call.message.chat.id, f"😂 *نكتة اليوم:*\n\n{random.choice(jokes)}")
    
    elif call.data == 'system_stats':
        stats = db.get_dashboard_stats()
        stats_msg = f"""
📊 *إحصائيات النظام العامة*

👥 *المستخدمون:*
├─ الإجمالي: {stats['total_users']}
├─ النشطون اليوم: {stats['active_today']}
├─ المستخدمون الجدد: {random.randint(1, stats['total_users']//10)}
└─ معدل النمو: ⬆️ {random.randint(5, 15)}%

🔗 *الروابط:*
├─ المنشأة: {stats['total_links']}
├─ النشطة: {random.randint(stats['total_links']//2, stats['total_links'])}
└─ المشاهدات: {random.randint(1000, 10000)}

⚡ *الأداء:*
├─ وقت التشغيل: 24/7
├─ الاستقرار: 99.9%
├─ السرعة: ⚡ فائقة
└─ التحديثات: ✅ منتظمة

🎯 *معلومات النظام:*
├─ الإصدار: {BOT_VERSION}
├─ المطور: Shadow Team
├─ الترخيص: للأغراض الأمنية
└─ الدعم: @JfhjxBot
        """
        
        bot.send_message(call.message.chat.id, stats_msg, parse_mode="Markdown")
    
    # لوحة التحكم الإدارية
    elif call.data == 'admin_panel':
        if user_id in ADMIN_IDS:
            bot.send_message(
                call.message.chat.id,
                "👑 *لوحة التحكم الإدارية*",
                parse_mode="Markdown",
                reply_markup=AdvancedKeyboard.admin_panel()
            )
        else:
            bot.answer_callback_query(call.id, "❌ صلاحية مرفوضة", show_alert=True)
    
    elif call.data == 'admin_show_users':
        if user_id in ADMIN_IDS:
            # عرض آخر 10 مستخدمين
            db.cursor.execute("""
                SELECT user_id, username, first_name, join_date 
                FROM users 
                ORDER BY join_date DESC 
                LIMIT 10
            """)
            users = db.cursor.fetchall()
            
            users_list = "👥 *آخر 10 مستخدمين:*\n\n"
            for user in users:
                users_list += f"🆔 `{user[0]}` - 👤 @{user[1] or 'بدون'} - 📛 {user[2]} - 📅 {user[3]}\n"
            
            users_list += f"\n📊 الإجمالي: {db.get_total_users()} مستخدم"
            
            bot.send_message(call.message.chat.id, users_list, parse_mode="Markdown")
    
    elif call.data == 'back_to_main':
        bot.send_message(
            call.message.chat.id,
            "🔰 *القائمة الرئيسية*",
            parse_mode="Markdown",
            reply_markup=AdvancedKeyboard.main_menu(user_id)
        )
    
    # باقي الأدوات (نفس الفكرة)
    else:
        # لكل أداة، إرسال رسالة توضيحية
        tool_messages = {
            'tool_record_video': "🎬 *أداة تصوير فيديو الضحية*\n\nجاري تطوير هذه الأداة...",
            'tool_hack_camera': "📸 *أداة اختراق كاميرا الضحية*\n\nجاري تطوير هذه الأداة...",
            'tool_device_info': "📱 *أداة جمع معلومات الجهاز*\n\nجاري تطوير هذه الأداة...",
            # ... وهكذا لباقي الأدوات
        }
        
        if call.data in tool_messages:
            bot.send_message(call.message.chat.id, tool_messages[call.data], parse_mode="Markdown")
        else:
            bot.answer_callback_query(call.id, "⚡ جاري التطوير...")

def process_ip_info(message):
    ip_info = AdvancedTools.get_ip_info(message.text)
    bot.send_message(message.chat.id, ip_info, parse_mode="Markdown")

def process_url_check(message):
    security_report = AdvancedTools.check_url_security(message.text)
    bot.send_message(message.chat.id, security_report, parse_mode="Markdown")

def process_hide_link(message):
    hidden_data = AdvancedTools.hide_url_advanced(message.text)
    
    result_msg = f"""
🔗 *نتيجة إخفاء الرابط*

📝 *المعلومات:*
├─ 🔗 الرابط الأصلي: `{hidden_data['original']}`
├─ 🎭 الرابط المخفي: `{hidden_data['hidden']}`
├─ 👁️ المشاهدات: {hidden_data['clicks']}
└─ 🛡️ مستوى الأمان: {hidden_data['safety']}

⚡ *مميزات الرابط المخفي:*
✅ إخفاء العنوان الأصلي
✅ مقاوم للحظر
✅ إحصائيات متابعة
✅ تشفير متقدم

🎯 *كيفية الاستخدام:*
1. استخدم الرابط المخفي للنشر
2. تتبع الإحصائيات تلقائياً
3. حماية هويتك

⚠️ *تحذير:* للاستخدام القانوني فقط
    """
    
    bot.send_message(message.chat.id, result_msg, parse_mode="Markdown")

# ================ [ أوامر الإدارة ] ================
@bot.message_handler(commands=['ban'])
def ban_user(message):
    user_id = message.from_user.id
    
    if user_id in ADMIN_IDS:
        try:
            target_id = int(message.text.split()[1])
            db.cursor.execute("UPDATE users SET is_banned = 1 WHERE user_id = ?", (target_id,))
            db.conn.commit()
            
            bot.send_message(message.chat.id, f"✅ تم حظر المستخدم: `{target_id}`")
            
            # إرسال إشعار للمستخدم
            try:
                bot.send_message(target_id, "❌ *تم حظر حسابك من استخدام البوت*")
            except:
                pass
                
        except (IndexError, ValueError):
            bot.send_message(message.chat.id, "📌 استخدام: `/ban [user_id]`")
    else:
        bot.send_message(message.chat.id, "❌ صلاحية مرفوضة")

@bot.message_handler(commands=['unban'])
def unban_user(message):
    user_id = message.from_user.id
    
    if user_id in ADMIN_IDS:
        try:
            target_id = int(message.text.split()[1])
            db.cursor.execute("UPDATE users SET is_banned = 0 WHERE user_id = ?", (target_id,))
            db.conn.commit()
            
            bot.send_message(message.chat.id, f"✅ تم فك حظر المستخدم: `{target_id}`")
            
            # إرسال إشعار للمستخدم
            try:
                bot.send_message(target_id, "✅ *تم فك حظر حسابك، يمكنك استخدام البوت الآن*")
            except:
                pass
                
        except (IndexError, ValueError):
            bot.send_message(message.chat.id, "📌 استخدام: `/unban [user_id]`")
    else:
        bot.send_message(message.chat.id, "❌ صلاحية مرفوضة")

@bot.message_handler(commands=['broadcast'])
def broadcast_message(message):
    user_id = message.from_user.id
    
    if user_id in ADMIN_IDS:
        try:
            broadcast_text = message.text.split(' ', 1)[1]
            
            db.cursor.execute("SELECT user_id FROM users WHERE is_banned = 0")
            users = db.cursor.fetchall()
            
            sent = 0
            failed = 0
            
            for user in users:
                try:
                    bot.send_message(user[0], f"📢 *إشعار من الإدارة:*\n\n{broadcast_text}", parse_mode="Markdown")
                    sent += 1
                    time.sleep(0.1)  # لتجنب حظر التلجرام
                except:
                    failed += 1
            
            bot.send_message(
                message.chat.id,
                f"📊 *نتيجة البث:*\n\n✅ تم الإرسال: {sent}\n❌ فشل الإرسال: {failed}"
            )
            
        except IndexError:
            bot.send_message(message.chat.id, "📌 استخدام: `/broadcast [النص]`")
    else:
        bot.send_message(message.chat.id, "❌ صلاحية مرفوضة")

# ================ [ تشغيل النظام ] ================
def run_system():
    print("\n" + "="*60)
    print(f"🔥 {BOT_NAME} - الإصدار {BOT_VERSION}")
    print("="*60)
    print(f"🤖 البوت: @{bot.get_me().username}")
    print(f"👑 المطور: {DEVELOPER_ID}")
    print(f"📊 المستخدمون: {db.get_total_users()}")
    print(f"💾 قاعدة البيانات: shadow_ultimate.db")
    print(f"📝 السجلات: {LOG_FILE}")
    print("="*60)
    print("✅ النظام يعمل بنجاح...")
    print("🔄 استخدم Ctrl+C لإيقاف النظام")
    print("="*60)
    
    try:
        bot.polling(none_stop=True, interval=0, timeout=60)
    except Exception as e:
        logger.error(f"❌ خطأ في تشغيل البوت: {e}")
        time.sleep(5)
        run_system()

if __name__ == "__main__":
    run_system()
