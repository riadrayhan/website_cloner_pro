import tkinter as tk
from tkinter import filedialog, messagebox
import requests
from bs4 import BeautifulSoup
import os
import shutil
import mimetypes
import re
import threading
from urllib.parse import urlparse, urljoin, unquote
import time
import customtkinter as ctk
import webbrowser
import http.server
import socketserver
from threading import Thread
import tempfile
from collections import deque
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException
import zipfile
from pathlib import Path

# Control variables for cancel
CANCELLED = False

# Initial CustomTkinter configuration
ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

# Professional color schemes
DARK_COLORS = {
    "primary_bg": "#0F0F23",
    "secondary_bg": "#1A1A2E",
    "card_bg": "#16213E",
    "accent_bg": "#0F3460",
    "text_primary": "#E94560",
    "text_secondary": "#FFFFFF",
    "text_muted": "#A8A8B3",
    "button_primary": "#E94560",
    "button_secondary": "#0F3460",
    "button_success": "#27AE60",
    "button_danger": "#E74C3C",
    "button_warning": "#F39C12",
    "border_color": "#2C3E50",
    "progress_bg": "#34495E",
    "progress_fill": "#E94560",
    "entry_bg": "#2C3E50",
    "hover_primary": "#D63447",
    "hover_secondary": "#1E4A72",
    "shadow": "#000000",
    "success": "#2ECC71",
    "error": "#E74C3C",
    "info": "#3498DB"
}

LIGHT_COLORS = {
    "primary_bg": "#F8F9FA",
    "secondary_bg": "#FFFFFF",
    "card_bg": "#FFFFFF",
    "accent_bg": "#F1F3F4",
    "text_primary": "#2C3E50",
    "text_secondary": "#34495E",
    "text_muted": "#7F8C8D",
    "button_primary": "#3498DB",
    "button_secondary": "#95A5A6",
    "button_success": "#27AE60",
    "button_danger": "#E74C3C",
    "button_warning": "#F39C12",
    "border_color": "#BDC3C7",
    "progress_bg": "#ECF0F1",
    "progress_fill": "#3498DB",
    "entry_bg": "#FFFFFF",
    "hover_primary": "#2980B9",
    "hover_secondary": "#7F8C8D",
    "shadow": "#BDC3C7",
    "success": "#27AE60",
    "error": "#E74C3C",
    "info": "#3498DB"
}

current_theme = "dark"

def apply_theme_colors():
    """Apply professional theme colors to the interface"""
    colors = DARK_COLORS if current_theme == "dark" else LIGHT_COLORS
    
    # Main application
    app.configure(fg_color=colors["primary_bg"])
    main_frame.configure(fg_color=colors["primary_bg"])
    
    # Header
    header_frame.configure(fg_color=colors["secondary_bg"])
    title_label.configure(
        text_color=colors["text_primary"],
        fg_color="transparent"
    )
    subtitle_label.configure(
        text_color=colors["text_muted"],
        fg_color="transparent"
    )
    
    # Theme toggle
    theme_toggle_button.configure(
        fg_color=colors["button_secondary"],
        text_color=colors["text_secondary"],
        text="☀️" if current_theme == "dark" else "🌙",
        hover_color=colors["hover_secondary"],
        border_color=colors["border_color"],
        border_width=1
    )
    
    # Form sections
    url_section.configure(fg_color=colors["card_bg"])
    folder_section.configure(fg_color=colors["card_bg"])
    progress_section.configure(fg_color=colors["card_bg"])
    
    # Labels
    for label in [url_label, output_folder_label, progress_title]:
        label.configure(
            text_color=colors["text_secondary"],
            fg_color="transparent"
        )
    
    # Entries
    entry_url.configure(
        fg_color=colors["entry_bg"],
        text_color=colors["text_secondary"],
        border_color=colors["border_color"],
        border_width=2
    )
    
    output_folder_display.configure(
        fg_color=colors["entry_bg"],
        text_color=colors["text_secondary"],
        border_color=colors["border_color"],
        border_width=2
    )
    
    # Buttons
    btn_choose_folder.configure(
        fg_color=colors["button_secondary"],
        text_color=colors["text_secondary"],
        hover_color=colors["hover_secondary"],
        border_color=colors["border_color"],
        border_width=1
    )
    
    btn_clone.configure(
        fg_color=colors["button_primary"],
        text_color=colors["text_secondary"],
        hover_color=colors["hover_primary"],
        border_width=0
    )
    
    btn_cancel.configure(
        fg_color=colors["button_danger"],
        text_color=colors["text_secondary"],
        hover_color="#C0392B",
        border_width=0
    )
    
    # Progress elements
    progress_bar.configure(
        progress_color=colors["progress_fill"],
        fg_color=colors["progress_bg"],
        border_color=colors["border_color"],
        border_width=1
    )
    
    progress_label.configure(
        text_color=colors["text_secondary"],
        fg_color="transparent"
    )
    
    stats_label.configure(
        text_color=colors["text_muted"],
        fg_color="transparent"
    )

def toggle_theme():
    """Toggle between light and dark theme with smooth transition"""
    global current_theme
    current_theme = "light" if current_theme == "dark" else "dark"
    ctk.set_appearance_mode(current_theme)
    apply_theme_colors()

class SeleniumWebCloner:
    def __init__(self):
        self.driver = None
        self.visited_urls = set()
        self.downloaded_resources = set()
        
    def setup_driver(self):
        """Setup Chrome driver with headless options"""
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36")
            
            self.driver = webdriver.Chrome(options=chrome_options)
            return True
        except Exception as e:
            print(f"Failed to setup Chrome driver: {e}")
            return False
    
    def get_all_links(self, url, base_domain):
        """Extract all internal links using Selenium"""
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Wait a bit more for dynamic content
            time.sleep(2)
            
            # Find all links
            links = self.driver.find_elements(By.TAG_NAME, "a")
            internal_links = set()
            
            for link in links:
                try:
                    href = link.get_attribute("href")
                    if href and not href.startswith(('#', 'javascript:', 'mailto:', 'tel:')):
                        parsed_url = urlparse(href)
                        if parsed_url.netloc == base_domain or not parsed_url.netloc:
                            # Convert relative URLs to absolute
                            if not parsed_url.netloc:
                                href = urljoin(url, href)
                            
                            # Clean URL (remove fragment)
                            clean_url = f"{urlparse(href).scheme}://{urlparse(href).netloc}{urlparse(href).path}"
                            if urlparse(href).query:
                                clean_url += f"?{urlparse(href).query}"
                            
                            internal_links.add(clean_url)
                except:
                    continue
            
            return internal_links
        except Exception as e:
            print(f"Error extracting links from {url}: {e}")
            return set()
    
    def get_page_content(self, url):
        """Get page content using Selenium"""
        try:
            self.driver.get(url)
            WebDriverWait(self.driver, 15).until(
                EC.presence_of_element_located((By.TAG_NAME, "body"))
            )
            
            # Wait for dynamic content to load
            time.sleep(3)
            
            # Execute JavaScript to ensure all content is loaded
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(1)
            
            return self.driver.page_source
        except Exception as e:
            print(f"Error getting content from {url}: {e}")
            return None
    
    def close(self):
        """Close the driver"""
        if self.driver:
            self.driver.quit()

def normalize_url(url):
    """Normalizes URLs by ensuring they have the correct protocol"""
    if not url:
        return url
        
    if url.startswith(('http://', 'https://')):
        return url
    
    https_url = f"https://{url}"
    
    try:
        response = requests.head(https_url, timeout=5)
        if response.status_code < 400:
            return https_url
    except Exception:
        pass
    
    return f"http://{url}"

def get_unique_folder_name(base_name):
    """Generates a unique folder name to avoid overwriting existing files"""
    if not os.path.exists(base_name):
        return base_name
    
    counter = 1
    while True:
        new_name = f"{base_name}_{counter}"
        if not os.path.exists(new_name):
            return new_name
        counter += 1

def extract_css_urls(css_content, base_url):
    """Extract image URLs from CSS rules"""
    extracted_urls = []
    
    patterns = [
        r'url\(["\']?(.*?)["\']?\)',
        r'@import\s+["\']([^"\']+)["\']',
        r'@import\s+url\(["\']?([^"\'()]+)["\']?\)'
    ]
    
    for pattern in patterns:
        for match in re.finditer(pattern, css_content, re.IGNORECASE):
            url = match.group(1).strip()
            if url and not url.startswith(('data:', 'javascript:', '#')):
                absolute_url = urljoin(base_url, url)
                extracted_urls.append(absolute_url)
    
    return extracted_urls

def create_zip_file(source_folder, zip_path):
    """Create a ZIP file from the cloned website folder"""
    try:
        with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
            for root, dirs, files in os.walk(source_folder):
                for file in files:
                    file_path = os.path.join(root, file)
                    arcname = os.path.relpath(file_path, source_folder)
                    zipf.write(file_path, arcname)
        return True
    except Exception as e:
        print(f"Error creating ZIP file: {e}")
        return False

def fetch_and_clone_website_selenium(source_url, output_folder, progress_callback=None):
    """Enhanced website cloning using Selenium for better scraping"""
    global CANCELLED
    
    cloner = SeleniumWebCloner()
    current_output_folder = None
    
    try:
        # Setup Selenium driver
        if not cloner.setup_driver():
            raise Exception("Failed to setup Chrome WebDriver. Please ensure Chrome is installed.")
        
        unique_output_folder = get_unique_folder_name(output_folder)
        current_output_folder = unique_output_folder
        
        if progress_callback:
            progress_callback(5, 'Initializing browser and analyzing website...', 
                            {'pages_found': 0, 'pages_processed': 0, 'resources_downloaded': 0})
        
        if os.path.exists(unique_output_folder):
            shutil.rmtree(unique_output_folder)
        os.makedirs(unique_output_folder)
        
        base_domain = urlparse(source_url).netloc
        pages_to_process = deque([source_url])
        processed_pages = set()
        all_resources = set()
        page_count = 0
        
        # First, discover all internal links
        if progress_callback:
            progress_callback(10, 'Discovering all website pages...', 
                            {'pages_found': 0, 'pages_processed': 0, 'resources_downloaded': 0})
        
        # Get all links from the main page
        initial_links = cloner.get_all_links(source_url, base_domain)
        for link in initial_links:
            if link not in pages_to_process:
                pages_to_process.append(link)
        
        if progress_callback:
            progress_callback(15, f'Found {len(pages_to_process)} pages to clone...', 
                            {'pages_found': len(pages_to_process), 'pages_processed': 0, 'resources_downloaded': 0})
        
        # Process all pages
        total_pages = len(pages_to_process)
        
        while pages_to_process and not CANCELLED:
            current_url = pages_to_process.popleft()
            
            if current_url in processed_pages:
                continue
                
            processed_pages.add(current_url)
            page_count += 1
            
            if progress_callback:
                progress_percent = 15 + int((page_count / total_pages) * 60)
                progress_callback(
                    progress_percent, 
                    f'Processing page {page_count}/{total_pages}: {urlparse(current_url).path or "/"}...',
                    {'pages_found': total_pages, 'pages_processed': page_count, 'resources_downloaded': len(all_resources)}
                )
            
            try:
                # Get page content using Selenium
                page_content = cloner.get_page_content(current_url)
                if not page_content:
                    continue
                
                soup = BeautifulSoup(page_content, 'html.parser')
                
                # Discover more links if this is early in the process
                if page_count <= 3:  # Only from first few pages to avoid infinite loops
                    new_links = cloner.get_all_links(current_url, base_domain)
                    for link in new_links:
                        if link not in processed_pages and link not in pages_to_process:
                            pages_to_process.append(link)
                            total_pages += 1
                
                # Process resources on this page
                page_resources = set()
                
                # Process internal styles
                for style_tag in soup.find_all('style'):
                    if style_tag.string:
                        css_urls = extract_css_urls(style_tag.string, current_url)
                        page_resources.update(css_urls)
                
                # Process inline style attributes
                for tag in soup.find_all(lambda tag: tag.has_attr('style')):
                    css_urls = extract_css_urls(tag['style'], current_url)
                    page_resources.update(css_urls)
                
                # Process all resource tags
                for tag in soup.find_all(['link', 'script', 'img', 'a', 'video', 'audio', 'source']):
                    attr = None
                    if tag.name == 'link' and tag.get('href'):
                        attr = 'href'
                    elif tag.name in ['script', 'img', 'video', 'audio'] and tag.get('src'):
                        attr = 'src'
                    elif tag.name == 'source' and tag.get('src'):
                        attr = 'src'
                    elif tag.name == 'a' and tag.get('href'):
                        attr = 'href'
                    
                    if attr:
                        url_val = tag[attr]
                        if not url_val.startswith(('http://', 'https://', 'mailto:', 'tel:', 'javascript:', '#', 'data:')):
                            absolute_url = urljoin(current_url, url_val)
                            local_path = get_local_path(absolute_url, unique_output_folder)
                            relative_path = os.path.relpath(local_path, os.path.dirname(get_local_path(current_url, unique_output_folder)))
                            tag[attr] = relative_path.replace('\\', '/')
                            
                            # Add to resources if it's not an HTML page
                            parsed_resource = urlparse(absolute_url)
                            if not parsed_resource.path.endswith(('.html', '.htm', '.php', '.asp', '.aspx')) or tag.name != 'a':
                                page_resources.add(absolute_url)
                
                # Save the HTML file
                local_path = get_local_path(current_url, unique_output_folder)
                os.makedirs(os.path.dirname(local_path), exist_ok=True)
                
                with open(local_path, 'w', encoding='utf-8') as file:
                    file.write(str(soup))
                
                all_resources.update(page_resources)
                
            except Exception as e:
                print(f"Error processing page {current_url}: {e}")
                continue
        
        if CANCELLED:
            if progress_callback:
                progress_callback(0, 'Process cancelled', {'pages_found': 0, 'pages_processed': 0, 'resources_downloaded': 0})
            return False, None, None, unique_output_folder
        
        # Download all resources
        if progress_callback:
            progress_callback(75, f'Downloading resources (0/{len(all_resources)})...', 
                            {'pages_found': total_pages, 'pages_processed': page_count, 'resources_downloaded': 0})
        
        downloaded_resources = 0
        for resource_url in all_resources:
            if CANCELLED:
                break
                
            save_resource(resource_url, unique_output_folder, source_url)
            downloaded_resources += 1
            
            if progress_callback and len(all_resources) > 0:
                progress_percent = 75 + int((downloaded_resources / len(all_resources)) * 20)
                progress_callback(progress_percent, f'Downloading resources ({downloaded_resources}/{len(all_resources)})...',
                                {'pages_found': total_pages, 'pages_processed': page_count, 'resources_downloaded': downloaded_resources})
        
        if CANCELLED:
            if progress_callback:
                progress_callback(0, 'Process cancelled', {'pages_found': 0, 'pages_processed': 0, 'resources_downloaded': 0})
            return False, None, None, unique_output_folder
        
        # Create ZIP file
        if progress_callback:
            progress_callback(95, 'Creating ZIP file...', 
                            {'pages_found': total_pages, 'pages_processed': page_count, 'resources_downloaded': downloaded_resources})
            
        zip_file_path = f"{unique_output_folder}.zip"
        create_zip_file(unique_output_folder, zip_file_path)
        
        if progress_callback:
            progress_callback(100, 'Completed successfully!', 
                            {'pages_found': total_pages, 'pages_processed': page_count, 'resources_downloaded': downloaded_resources})
            
        return True, unique_output_folder, zip_file_path, None
        
    except Exception as e:
        print(f"An error occurred: {e}")
        if progress_callback:
            progress_callback(0, f"Error: {str(e)}", {'pages_found': 0, 'pages_processed': 0, 'resources_downloaded': 0})
        return False, None, None, current_output_folder
    finally:
        cloner.close()

def get_local_path(url, output_dir):
    """Get the local file path for a given URL"""
    parsed_url = urlparse(url)
    path = unquote(parsed_url.path)
    
    if not path or path == '/':
        return os.path.join(output_dir, 'index.html')
    
    path = path.lstrip('/')
    
    if not os.path.splitext(path)[1]:
        path = os.path.join(path, 'index.html')
    
    return os.path.join(output_dir, path)

def save_resource(resource_url, output_dir, source_url):
    """Save a resource (image, CSS, JS, etc.) to the local directory"""
    try:
        parsed_url = urlparse(resource_url)
        
        if parsed_url.scheme not in ('http', 'https', ''):
            return
        
        if not parsed_url.scheme:
            resource_url = urljoin(source_url, resource_url)
            parsed_url = urlparse(resource_url)
            
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Referer': source_url
        }
        
        response = requests.get(resource_url, stream=True, headers=headers, timeout=15)
        response.raise_for_status()

        resource_path = get_local_path(resource_url, output_dir)
        os.makedirs(os.path.dirname(resource_path), exist_ok=True)
        
        content_type = response.headers.get('Content-Type', '')
        extension = os.path.splitext(resource_path)[1].lower()
        
        if 'text/' in content_type or extension in ('.css', '.js', '.html', '.htm', '.svg', '.xml'):
            with open(resource_path, 'w', encoding='utf-8') as file:
                file.write(response.text)
                
            if extension == '.css':
                css_urls = extract_css_urls(response.text, resource_url)
                for css_url in css_urls:
                    if not css_url.startswith('data:'):
                        save_resource(css_url, output_dir, resource_url)
        else:
            with open(resource_path, 'wb') as file:
                shutil.copyfileobj(response.raw, file)
                
    except Exception as e:
        print(f"Failed to save resource {resource_url}: {e}")

def update_progress(value, message, stats=None):
    """Professional progress update with smooth animations"""
    colors = DARK_COLORS if current_theme == "dark" else LIGHT_COLORS
    
    if value == 0 and "cancelled" in message.lower():
        progress_label.configure(text=message, text_color=colors["error"])
        progress_bar.set(0)
        stats_label.configure(text="⚠️ Process cancelled")
    elif value == 0 and "error" in message.lower():
        progress_label.configure(text=message, text_color=colors["error"])
        progress_bar.set(0)
        stats_label.configure(text="❌ Error occurred")
    else:
        normalized_value = value / 100
        progress_bar.set(normalized_value)
        
        # Dynamic color based on progress
        if value >= 100:
            progress_label.configure(text=message, text_color=colors["success"])
        elif value >= 75:
            progress_label.configure(text=message, text_color=colors["info"])
        else:
            progress_label.configure(text=message, text_color=colors["text_secondary"])
        
        if stats:
            stats_text = f"📄 Pages: {stats.get('pages_processed', 0)}/{stats.get('pages_found', 0)} • 📦 Resources: {stats.get('resources_downloaded', 0)}"
            stats_label.configure(text=stats_text)
    
    app.update()

def cancel_process():
    """Professional cancel confirmation dialog"""
    global CANCELLED
    
    if messagebox.askyesno("Cancel Process", 
                          "Are you sure you want to cancel the website cloning process?\n\nAll progress will be lost.",
                          icon='warning'):
        CANCELLED = True
        update_progress(0, "🛑 Cancelling process...")
        btn_clone.configure(state="normal")
        btn_cancel.configure(state="disabled")

def start_local_server(folder_path, port=8000):
    """Start a local HTTP server to preview the cloned website"""
    global server_thread, httpd, current_port
    
    stop_local_server()
    
    try:
        current_port = port
        original_dir = os.getcwd()
        os.chdir(folder_path)
        
        handler = http.server.SimpleHTTPRequestHandler
        httpd = socketserver.TCPServer(("", port), handler)
        
        def serve():
            httpd.serve_forever()
        
        server_thread = Thread(target=serve, daemon=True)
        server_thread.start()
        
        os.chdir(original_dir)
        return f"http://localhost:{port}"
    except Exception as e:
        print(f"Error starting server: {e}")
        return None

def stop_local_server():
    """Stop the local HTTP server"""
    global server_thread, httpd
    
    if httpd:
        httpd.shutdown()
        httpd = None
    
    if server_thread:
        server_thread = None

def show_preview_dialog(folder_path, zip_path):
    """Professional success dialog with enhanced preview options"""
    colors = DARK_COLORS if current_theme == "dark" else LIGHT_COLORS
    
    preview_window = ctk.CTkToplevel(app)
    preview_window.title("🎉 Cloning Complete!")
    preview_window.geometry("600x550")
    preview_window.resizable(False, False)
    preview_window.configure(fg_color=colors["primary_bg"])
    
    preview_window.transient(app)
    preview_window.grab_set()
    
    # Center the window
    x = app.winfo_x() + (app.winfo_width() // 2) - (600 // 2)
    y = app.winfo_y() + (app.winfo_height() // 2) - (550 // 2)
    preview_window.geometry(f"+{x}+{y}")
    
    # Main container
    main_container = ctk.CTkFrame(preview_window, fg_color=colors["secondary_bg"], corner_radius=20)
    main_container.pack(fill="both", expand=True, padx=20, pady=20)
    
    # Success header
    header_frame = ctk.CTkFrame(main_container, fg_color=colors["card_bg"], corner_radius=15)
    header_frame.pack(fill="x", padx=20, pady=(20, 15))
    
    success_icon = ctk.CTkLabel(
        header_frame,
        text="🎉",
        font=ctk.CTkFont(size=60),
        fg_color="transparent"
    )
    success_icon.pack(pady=(20, 5))
    
    success_title = ctk.CTkLabel(
        header_frame,
        text="Website Successfully Cloned!",
        font=ctk.CTkFont(size=24, weight="bold"),
        text_color=colors["text_primary"],
        fg_color="transparent"
    )
    success_title.pack(pady=(0, 5))
    
    success_desc = ctk.CTkLabel(
        header_frame,
        text="Your website has been completely cloned with all pages, resources, and assets.\nReady for offline viewing and deployment.",
        font=ctk.CTkFont(size=14),
        text_color=colors["text_muted"],
        fg_color="transparent",
        wraplength=450,
        justify="center"
    )
    success_desc.pack(pady=(0, 20))
    
    # File info section
    info_frame = ctk.CTkFrame(main_container, fg_color=colors["accent_bg"], corner_radius=12)
    info_frame.pack(fill="x", padx=20, pady=(0, 15))
    
    folder_info = ctk.CTkLabel(
        info_frame,
        text=f"📁 Folder: {os.path.basename(folder_path)}",
        font=ctk.CTkFont(size=13, weight="bold"),
        text_color=colors["text_secondary"],
        fg_color="transparent",
        anchor="w"
    )
    folder_info.pack(anchor="w", padx=20, pady=(15, 5))
    
    if zip_path:
        zip_info = ctk.CTkLabel(
            info_frame,
            text=f"📦 Archive: {os.path.basename(zip_path)}",
            font=ctk.CTkFont(size=13, weight="bold"),
            text_color=colors["text_secondary"],
            fg_color="transparent",
            anchor="w"
        )
        zip_info.pack(anchor="w", padx=20, pady=(5, 15))
    
    # Action buttons
    actions_frame = ctk.CTkFrame(main_container, fg_color="transparent")
    actions_frame.pack(fill="x", padx=20, pady=(0, 20))
    
    def open_in_browser():
        server_url = start_local_server(folder_path)
        if server_url:
            webbrowser.open(f"{server_url}/index.html")
            preview_window.destroy()
        else:
            messagebox.showerror("Server Error", "Failed to start local preview server")
    
    def open_folder():
        try:
            if os.name == 'nt':
                os.startfile(folder_path)
            elif os.name == 'posix':
                os.system(f'open "{folder_path}"' if os.uname().sysname == 'Darwin' else f'xdg-open "{folder_path}"')
            preview_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open folder: {e}")
    
    def open_zip_location():
        try:
            zip_dir = os.path.dirname(zip_path)
            if os.name == 'nt':
                os.startfile(zip_dir)
            elif os.name == 'posix':
                os.system(f'open "{zip_dir}"' if os.uname().sysname == 'Darwin' else f'xdg-open "{zip_dir}"')
            preview_window.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Failed to open ZIP location: {e}")
    
    # Primary action button
    browser_button = ctk.CTkButton(
        actions_frame,
        text="🌐 Preview Website",
        command=open_in_browser,
        width=250,
        height=50,
        corner_radius=12,
        font=ctk.CTkFont(size=16, weight="bold"),
        fg_color=colors["button_primary"],
        hover_color=colors["hover_primary"],
        text_color=colors["text_secondary"]
    )
    browser_button.pack(pady=(10, 8))
    
    # Secondary action buttons container
    secondary_buttons_frame = ctk.CTkFrame(actions_frame, fg_color="transparent")
    secondary_buttons_frame.pack(pady=(8, 10))
    
    folder_button = ctk.CTkButton(
        secondary_buttons_frame,
        text="📁 Open Folder",
        command=open_folder,
        width=120,
        height=40,
        corner_radius=10,
        font=ctk.CTkFont(size=13, weight="bold"),
        fg_color=colors["button_secondary"],
        hover_color=colors["hover_secondary"],
        text_color=colors["text_secondary"]
    )
    folder_button.pack(side="left", padx=(0, 5))
    
    if zip_path:
        zip_button = ctk.CTkButton(
            secondary_buttons_frame,
            text="📦 ZIP Location",
            command=open_zip_location,
            width=120,
            height=40,
            corner_radius=10,
            font=ctk.CTkFont(size=13, weight="bold"),
            fg_color=colors["button_secondary"],
            hover_color=colors["hover_secondary"],
            text_color=colors["text_secondary"]
        )
        zip_button.pack(side="left", padx=(5, 0))
    
    # Close button
    close_button = ctk.CTkButton(
        main_container,
        text="Close",
        command=preview_window.destroy,
        width=100,
        height=35,
        corner_radius=8,
        font=ctk.CTkFont(size=12),
        fg_color=colors["button_secondary"],
        hover_color=colors["hover_secondary"],
        text_color=colors["text_secondary"]
    )
    close_button.pack(pady=(0, 20))

def choose_output_folder():
    """Professional folder selection with validation"""
    folder = filedialog.askdirectory(
        title="Select Output Directory",
        initialdir=os.path.expanduser("~")
    )
    if folder:
        output_folder_path.set(folder)
        output_folder_display.configure(state="normal")
        output_folder_display.delete(0, "end")
        output_folder_display.insert(0, folder)
        output_folder_display.configure(state="readonly")

def clone_site_thread():
    """Enhanced cloning initiation with validation"""
    global CANCELLED
    
    url = entry_url.get().strip()
    
    if not url:
        messagebox.showerror("Input Required", "Please enter a website URL to clone.")
        entry_url.focus()
        return
    
    output_dir = output_folder_path.get()
    if not output_dir:
        messagebox.showerror("Output Directory Required", "Please select an output directory for the cloned website.")
        return
    
    # Validate URL format
    if not url.startswith(('http://', 'https://', 'www.')):
        if not url.replace('.', '').replace('-', '').replace('_', '').replace('/', '').isalnum():
            messagebox.showerror("Invalid URL", "Please enter a valid website URL.")
            entry_url.focus()
            return
    
    url = normalize_url(url)
    
    # Generate professional output folder name
    domain = urlparse(url).netloc.replace('www.', '').replace('.', '_')
    timestamp = time.strftime("%Y%m%d_%H%M%S")
    output_folder = os.path.join(output_dir, f"website_clone_{domain}_{timestamp}")
    
    # Update UI state
    btn_clone.configure(state="disabled", text="🔄 Cloning...")
    btn_cancel.configure(state="normal")
    entry_url.configure(state="disabled")
    btn_choose_folder.configure(state="disabled")
    
    CANCELLED = False
    
    # Start cloning in separate thread
    threading.Thread(target=lambda: execute_cloning(url, output_folder), daemon=True).start()

def execute_cloning(url, output_folder):
    """Execute the cloning process with professional error handling"""
    try:
        success, folder_path, zip_path, error_folder = fetch_and_clone_website_selenium(
            url, 
            output_folder, 
            update_progress
        )
            
        app.after(0, lambda: complete_cloning(success, zip_path, folder_path, error_folder))
            
    except Exception as e:
        error_message = str(e)
        app.after(0, lambda: handle_error(error_message))

def complete_cloning(success, zip_path, folder_path, error_folder):
    """Professional completion handling"""
    # Restore UI state
    btn_clone.configure(state="normal", text="🚀 Start Cloning")
    btn_cancel.configure(state="disabled")
    entry_url.configure(state="normal")
    btn_choose_folder.configure(state="normal")
    
    if success and folder_path:
        show_preview_dialog(folder_path, zip_path)
    elif error_folder and os.path.exists(error_folder):
        # Clean up incomplete folder
        try:
            shutil.rmtree(error_folder)
        except:
            pass

def handle_error(error_message):
    """Professional error handling"""
    # Restore UI state
    btn_clone.configure(state="normal", text="🚀 Start Cloning")
    btn_cancel.configure(state="disabled")
    entry_url.configure(state="normal")
    btn_choose_folder.configure(state="normal")
    
    messagebox.showerror("Cloning Error", f"An error occurred during the cloning process:\n\n{error_message}")
    update_progress(0, "❌ Cloning failed")

# Global variables for server
server_thread = None
httpd = None
current_port = 8000

# Main application setup with professional design
app = ctk.CTk()
app.title("Riad Website Cloner")
app.geometry("900x800")
app.minsize(800, 700)

# Global variable for output folder path
output_folder_path = tk.StringVar()

# Main container with gradient-like background
main_frame = ctk.CTkScrollableFrame(app, corner_radius=0)
main_frame.pack(fill="both", expand=True, padx=0, pady=0)

# Professional header section
header_frame = ctk.CTkFrame(main_frame, corner_radius=0, height=110)
header_frame.pack(fill="x", padx=0, pady=0)
header_frame.pack_propagate(False)

# Header content container
header_content = ctk.CTkFrame(header_frame, fg_color="transparent")
header_content.pack(fill="both", expand=True, padx=30, pady=20)

# Title and theme toggle container
header_top = ctk.CTkFrame(header_content, fg_color="transparent")
header_top.pack(fill="x")

# Title section
title_container = ctk.CTkFrame(header_top, fg_color="transparent")
title_container.pack(side="left", fill="both", expand=True)

title_label = ctk.CTkLabel(
    title_container,
    text="Riad Website Cloner",
    font=ctk.CTkFont(size=36, weight="bold"),
    anchor="w"
)
title_label.pack(anchor="w")

subtitle_label = ctk.CTkLabel(
    title_container,
    text="Professional Website Cloning & Archiving Solution",
    font=ctk.CTkFont(size=14),
    anchor="w"
)
subtitle_label.pack(anchor="w", pady=(5, 0))

# Theme toggle button (professional design)
theme_toggle_button = ctk.CTkButton(
    header_top,
    text="🌙",
    width=60,
    height=50,
    corner_radius=15,
    command=toggle_theme,
    font=ctk.CTkFont(size=20)
)
theme_toggle_button.pack(side="right", padx=(20, 0))

# Main content area
content_frame = ctk.CTkFrame(main_frame, fg_color="transparent")
content_frame.pack(fill="both", expand=True, padx=20, pady=(20, 30))

# URL Input Section
url_section = ctk.CTkFrame(content_frame, corner_radius=15)
url_section.pack(fill="x", pady=(0, 20))

url_label = ctk.CTkLabel(
    url_section,
    text="🌐 Website URL",
    font=ctk.CTkFont(size=18, weight="bold"),
    anchor="w"
)
url_label.pack(anchor="w", padx=25, pady=(25, 10))

entry_url = ctk.CTkEntry(
    url_section,
    placeholder_text="Enter the complete website URL (e.g., https://example.com)",
    height=50,
    font=ctk.CTkFont(size=14),
    corner_radius=12
)
entry_url.pack(fill="x", padx=25, pady=(0, 25))

# Output Directory Section
folder_section = ctk.CTkFrame(content_frame, corner_radius=15)
folder_section.pack(fill="x", pady=(0, 20))

output_folder_label = ctk.CTkLabel(
    folder_section,
    text="📁 Output Directory",
    font=ctk.CTkFont(size=18, weight="bold"),
    anchor="w"
)
output_folder_label.pack(anchor="w", padx=25, pady=(25, 10))

# Folder selection container
folder_input_frame = ctk.CTkFrame(folder_section, fg_color="transparent")
folder_input_frame.pack(fill="x", padx=25, pady=(0, 25))
folder_input_frame.grid_columnconfigure(0, weight=1)

output_folder_display = ctk.CTkEntry(
    folder_input_frame,
    placeholder_text="Select destination folder for cloned website",
    height=50,
    font=ctk.CTkFont(size=14),
    state="readonly",
    corner_radius=12
)
output_folder_display.grid(row=0, column=0, sticky="ew", padx=(0, 15))

btn_choose_folder = ctk.CTkButton(
    folder_input_frame,
    text="Browse",
    command=choose_output_folder,
    width=120,
    height=50,
    font=ctk.CTkFont(size=14, weight="bold"),
    corner_radius=12
)
btn_choose_folder.grid(row=0, column=1)

# Progress Section
progress_section = ctk.CTkFrame(content_frame, corner_radius=15)
progress_section.pack(fill="x", pady=(0, 20))

progress_title = ctk.CTkLabel(
    progress_section,
    text="📊 Cloning Progress",
    font=ctk.CTkFont(size=18, weight="bold"),
    anchor="w"
)
progress_title.pack(anchor="w", padx=25, pady=(25, 15))

# Progress bar with professional styling
progress_bar = ctk.CTkProgressBar(
    progress_section,
    height=35,
    corner_radius=17
)
progress_bar.pack(fill="x", padx=25, pady=(0, 15))
progress_bar.set(0)

# Progress label
progress_label = ctk.CTkLabel(
    progress_section,
    text="Ready to clone website • Click 'Start Cloning' to begin",
    font=ctk.CTkFont(size=14),
    wraplength=700
)
progress_label.pack(padx=25, pady=(0, 10))

# Statistics label
stats_label = ctk.CTkLabel(
    progress_section,
    text="📄 Pages: 0/0 • 📦 Resources: 0",
    font=ctk.CTkFont(size=12)
)
stats_label.pack(padx=25, pady=(0, 25))

# Action Buttons Section
buttons_container = ctk.CTkFrame(content_frame, fg_color="transparent")
buttons_container.pack(fill="x")

# Buttons frame centered
buttons_frame = ctk.CTkFrame(buttons_container, fg_color="transparent")
buttons_frame.pack(expand=True)

btn_clone = ctk.CTkButton(
    buttons_frame,
    text="🚀 Start Cloning",
    command=clone_site_thread,
    width=200,
    height=60,
    corner_radius=15,
    font=ctk.CTkFont(size=18, weight="bold")
)
btn_clone.pack(side="left", padx=(0, 15))

btn_cancel = ctk.CTkButton(
    buttons_frame,
    text="⛔ Cancel",
    command=cancel_process,
    width=200,
    height=60,
    corner_radius=15,
    state="disabled",
    font=ctk.CTkFont(size=18, weight="bold")
)
btn_cancel.pack(side="left", padx=(15, 0))

# Apply initial professional theme
apply_theme_colors()

# Professional cleanup on exit
def on_closing():
    """Professional application shutdown"""
    try:
        stop_local_server()
    except:
        pass
    finally:
        app.destroy()

app.protocol("WM_DELETE_WINDOW", on_closing)

# Start the professional application
if __name__ == "__main__":
    app.mainloop()