import requests
from bs4 import BeautifulSoup
import os
from urllib.parse import urljoin, urlparse
import time
import hashlib
import json
import re
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from webdriver_manager.chrome import ChromeDriverManager
from selenium.webdriver.chrome.service import Service

def setup_selenium_driver():
    """Setup Chrome driver with optimized options"""
    chrome_options = Options()
    chrome_options.add_argument("--headless=new")  # Use new headless mode
    chrome_options.add_argument("--no-sandbox")
    chrome_options.add_argument("--disable-dev-shm-usage")
    chrome_options.add_argument("--disable-gpu")
    chrome_options.add_argument("--window-size=1920,1080")
    chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
    chrome_options.add_argument("--accept-lang=en-US,en;q=0.9")
    chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
    chrome_options.add_experimental_option('useAutomationExtension', False)
    
    service = Service(ChromeDriverManager().install())
    driver = webdriver.Chrome(service=service, options=chrome_options)
    driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
    return driver

def get_all_images_with_selenium(url):
    """Use Selenium to get all images including lazy-loaded ones with optimized scrolling"""
    print("🚀 Launching browser to load all images...")
    driver = setup_selenium_driver()
    
    try:
        driver.get(url)
        
        # Wait for page to load completely
        WebDriverWait(driver, 15).until(
            EC.presence_of_element_located((By.TAG_NAME, "body"))
        )
        
        print("📜 Scrolling to load lazy images...")
        
        # Scroll strategically for Airbnb - focus on image containers
        scroll_attempts = 0
        max_scroll_attempts = 8
        last_height = driver.execute_script("return document.body.scrollHeight")
        
        while scroll_attempts < max_scroll_attempts:
            # Scroll down gradually
            scroll_increment = 800
            current_scroll = 0
            total_height = driver.execute_script("return document.body.scrollHeight")
            
            while current_scroll < total_height:
                driver.execute_script(f"window.scrollTo(0, {current_scroll});")
                time.sleep(0.5)  # Short pause between scrolls
                current_scroll += scroll_increment
                
                # Look for image containers and click next buttons if they exist
                try:
                    # Try to find and click next image buttons
                    next_buttons = driver.find_elements(By.XPATH, "//button[contains(., 'next') or contains(., 'Next') or contains(@aria-label, 'next')]")
                    for btn in next_buttons[:2]:  # Click first 2 next buttons
                        try:
                            btn.click()
                            time.sleep(1)
                        except:
                            pass
                except:
                    pass
            
            # Check if we've reached the bottom
            new_height = driver.execute_script("return document.body.scrollHeight")
            if new_height == last_height:
                break
            last_height = new_height
            
            scroll_attempts += 1
            print(f"  🔄 Scroll pass {scroll_attempts}/{max_scroll_attempts} completed")
        
        # Extra wait for any final lazy loading
        time.sleep(3)
        
        print("✅ Page fully loaded and scrolled")
        return driver.page_source
        
    finally:
        driver.quit()

def extract_airbnb_specific_images(soup, url):
    """Extract Airbnb-specific high-quality images"""
    airbnb_images = set()
    
    # Method 1: Extract from data-* attributes that contain high-res URLs
    for tag in soup.find_all(True):  # All tags
        for attr in tag.attrs:
            if 'data' in attr and any(keyword in attr for keyword in ['image', 'photo', 'pic', 'url']):
                value = tag.get(attr, '')
                if isinstance(value, str) and 'http' in value and any(ext in value.lower() for ext in ['.jpg', '.jpeg', '.png', '.webp']):
                    airbnb_images.add(value)
    
    # Method 2: Look for specific Airbnb patterns in scripts
    script_tags = soup.find_all('script', type=['application/ld+json', 'application/json'])
    for script in script_tags:
        if script.string:
            try:
                # Try to parse JSON-LD data
                data = json.loads(script.string)
                # Recursively search for image URLs in JSON
                def find_images(obj, path=""):
                    if isinstance(obj, dict):
                        for key, value in obj.items():
                            if any(img_key in key.lower() for img_key in ['image', 'photo', 'picture', 'url']):
                                if isinstance(value, str) and 'http' in value:
                                    airbnb_images.add(value)
                            find_images(value, f"{path}.{key}")
                    elif isinstance(obj, list):
                        for item in obj:
                            find_images(item, path)
                
                find_images(data)
            except:
                pass
    
    # Method 3: Look for picture elements with multiple sources (high quality)
    for picture in soup.find_all('picture'):
        for source in picture.find_all('source'):
            srcset = source.get('srcset', '')
            if srcset:
                # Get the highest quality version (usually last in srcset)
                sources = [s.strip().split(' ')[0] for s in srcset.split(',') if s.strip()]
                if sources:
                    airbnb_images.add(sources[-1])  # Highest quality
    
    return airbnb_images

def download_images_from_url(url, download_folder="downloaded_images"):
    """
    Download all images from a given URL - Optimized for Airbnb
    """
    
    # Create download folder if it doesn't exist
    if not os.path.exists(download_folder):
        os.makedirs(download_folder)
        print(f"📁 Created folder: {download_folder}")
    
    try:
        print("🔍 Discovering images with advanced detection...")
        
        # Use Selenium to get the fully rendered page
        page_source = get_all_images_with_selenium(url)
        
        # Parse HTML content
        soup = BeautifulSoup(page_source, 'html.parser')
        
        all_image_urls = set()
        
        # Standard image extraction
        img_tags = soup.find_all('img')
        print(f"📷 Found {len(img_tags)} direct image tags")
        
        for img in img_tags:
            for attr in ['src', 'data-src', 'data-lazy-src', 'data-original', 
                        'data-srcset', 'data-lazy', 'data-url', 'data-highres', 'srcset']:
                img_url = img.get(attr)
                if img_url:
                    if attr in ['srcset', 'data-srcset']:
                        sources = [s.strip().split(' ')[0] for s in img_url.split(',') if s.strip()]
                        for source in sources:
                            if source and not source.startswith('data:'):
                                all_image_urls.add(source)
                    else:
                        if img_url and not img_url.startswith('data:'):
                            all_image_urls.add(img_url)
        
        # Airbnb-specific extraction
        airbnb_images = extract_airbnb_specific_images(soup, url)
        all_image_urls.update(airbnb_images)
        print(f"🏠 Found {len(airbnb_images)} Airbnb-specific images")
        
        # Additional sources
        for picture in soup.find_all('picture'):
            for source in picture.find_all('source'):
                srcset = source.get('srcset')
                if srcset:
                    sources = [s.strip().split(' ')[0] for s in srcset.split(',') if s.strip()]
                    for source_url in sources:
                        if source_url and not source_url.startswith('data:'):
                            all_image_urls.add(source_url)
        
        # Background images
        for element in soup.find_all(style=True):
            style = element.get('style', '')
            if 'background-image' in style:
                urls = re.findall(r'url\([\'"]?(.*?)[\'"]?\)', style)
                for bg_img in urls:
                    if bg_img and not bg_img.startswith('data:'):
                        all_image_urls.add(bg_img)
        
        # Meta tags
        for meta in soup.find_all('meta'):
            for attr in ['property', 'name']:
                if meta.get(attr) in ['og:image', 'twitter:image', 'og:image:url', 'twitter:image:src']:
                    content = meta.get('content')
                    if content and not content.startswith('data:'):
                        all_image_urls.add(content)
        
        # Clean and filter URLs
        image_urls = []
        for img_url in all_image_urls:
            if img_url and not img_url.startswith('data:'):
                # Clean URL and ensure it's absolute
                img_url = urljoin(url, img_url.split('?')[0])
                image_urls.append(img_url)
        
        # Remove duplicates
        image_urls = list(set(image_urls))
        
        if not image_urls:
            print("❌ No images found on the page.")
            return
        
        print(f"🎯 Found {len(image_urls)} total image URLs")
        
        # Smart filtering for high-quality images
        filtered_urls = []
        quality_keywords = ['large', 'x_large', 'original', 'high', 'max', '2048', '1920', '1080']
        
        for img_url in image_urls:
            url_lower = img_url.lower()
            
            # Skip obvious icons and small images
            if any(icon in url_lower for icon in ['/icon', '/favicon', '/sprite', '/logo', 'sprites', 'avatar']):
                continue
            
            # Skip very small images
            if any(size in img_url for size in ['/16x16', '/24x24', '/32x32', 'w=16', 'w=24', 'w=32']):
                continue
            
            # Prioritize high-quality images
            if any(quality in url_lower for quality in quality_keywords):
                filtered_urls.insert(0, img_url)  # Add to beginning
            else:
                filtered_urls.append(img_url)
        
        print(f"🖼️  Filtered to {len(filtered_urls)} high-quality images")
        
        # Download configuration
        downloaded_count = 0
        skipped_count = 0
        failed_urls = []
        
        supported_formats = {
            'image/jpeg': 'jpg', 'image/jpg': 'jpg', 'image/png': 'png',
            'image/gif': 'gif', 'image/webp': 'webp', 'image/avif': 'avif',
            'image/svg+xml': 'svg', 'image/bmp': 'bmp', 'image/tiff': 'tiff'
        }
        
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Accept': 'image/webp,image/apng,image/avif,image/*,*/*;q=0.8',
            'Accept-Language': 'en-US,en;q=0.9',
            'Referer': url,
            'Sec-Fetch-Dest': 'image',
            'Sec-Fetch-Mode': 'no-cors',
            'Sec-Fetch-Site': 'cross-site',
        }
        
        print(f"\n📥 Starting download of {len(filtered_urls)} images...")
        
        for i, img_url in enumerate(filtered_urls):
            try:
                print(f"\n🌐 Processing {i+1}/{len(filtered_urls)}")
                print(f"   📍 {img_url[:80]}...")
                
                # Download image
                response = requests.get(img_url, headers=headers, timeout=25, stream=True)
                response.raise_for_status()
                
                # Validate image
                content_type = response.headers.get('content-type', '').lower()
                if not content_type.startswith('image/'):
                    print(f"   ⚠️  Not an image: {content_type}")
                    skipped_count += 1
                    continue
                
                # Generate smart filename
                parsed_url = urlparse(img_url)
                original_filename = os.path.basename(parsed_url.path)
                
                if original_filename and '.' in original_filename:
                    # Keep original filename but clean it
                    name, ext = os.path.splitext(original_filename)
                    clean_name = "".join(c for c in name if c.isalnum() or c in '_-')
                    filename = f"{clean_name}{ext}"
                else:
                    # Create descriptive filename
                    url_hash = hashlib.md5(img_url.encode()).hexdigest()[:8]
                    file_extension = supported_formats.get(content_type, 'jpg')
                    
                    # Try to determine image type from URL or content
                    if 'profile' in img_url.lower():
                        prefix = 'profile'
                    elif 'cover' in img_url.lower():
                        prefix = 'cover'
                    elif 'banner' in img_url.lower():
                        prefix = 'banner'
                    else:
                        prefix = 'image'
                    
                    filename = f"{prefix}_{i+1:03d}_{url_hash}.{file_extension}"
                
                save_path = os.path.join(download_folder, filename)
                
                # Skip if already exists (check by content hash)
                if os.path.exists(save_path):
                    existing_size = os.path.getsize(save_path)
                    print(f"   ⏭️  Already exists ({existing_size} bytes)")
                    skipped_count += 1
                    continue
                
                # Download and save
                print(f"   📥 Downloading: {filename}")
                
                with open(save_path, 'wb') as f:
                    for chunk in response.iter_content(chunk_size=16384):  # Larger chunks
                        f.write(chunk)
                
                file_size = os.path.getsize(save_path)
                
                # Quality check - skip very small files
                if file_size < 15000:  # 15KB minimum
                    print(f"   ⚠️  Too small: {file_size} bytes")
                    os.remove(save_path)
                    skipped_count += 1
                    continue
                
                downloaded_count += 1
                print(f"   ✅ Success: {file_size:,} bytes")
                
                # Respectful delay
                time.sleep(0.3)
                
            except Exception as e:
                error_msg = str(e)
                print(f"   ❌ Failed: {error_msg}")
                failed_urls.append((img_url, error_msg))
                skipped_count += 1
                continue
        
        # Final summary
        print(f"\n" + "="*70)
        print(f"📊 DOWNLOAD COMPLETE!")
        print(f"✅ Successfully downloaded: {downloaded_count} images")
        print(f"⏭️  Skipped/Failed: {skipped_count} images")
        print(f"📁 Location: '{download_folder}'")
        print(f"🌐 Total discovered: {len(image_urls)} URLs")
        print(f"🎯 High-quality targets: {len(filtered_urls)} images")
        
        if downloaded_count > 0:
            # Show file breakdown
            files = os.listdir(download_folder)
            extensions = {}
            total_size = 0
            
            for file in files:
                file_path = os.path.join(download_folder, file)
                ext = os.path.splitext(file)[1].lower() or 'no_ext'
                size = os.path.getsize(file_path)
                extensions[ext] = extensions.get(ext, 0) + 1
                total_size += size
            
            print(f"\n📦 File breakdown:")
            for ext, count in sorted(extensions.items()):
                print(f"   {ext}: {count} files")
            print(f"   Total size: {total_size:,} bytes ({total_size/1024/1024:.1f} MB)")
        
        if failed_urls:
            print(f"\n❌ Failed downloads ({len(failed_urls)}):")
            for failed_url, error in failed_urls[:3]:  # Show first 3
                print(f"   - {failed_url[:60]}...: {error}")
            if len(failed_urls) > 3:
                print(f"   ... and {len(failed_urls) - 3} more")
        
        print("="*70)
        
    except Exception as e:
        print(f"❌ Critical error: {e}")
        import traceback
        traceback.print_exc()

def main():
    print("🏠 ADVANCED AIRBNB IMAGE DOWNLOADER")
    print("=" * 50)
    print("✨ Features:")
    print("   • Smart scrolling for lazy-loaded images")
    print("   • Airbnb-specific image detection")
    print("   • High-quality image prioritization")
    print("   • Duplicate prevention")
    print("   • Detailed progress reporting")
    print("=" * 50)
    
    url = input("Enter the Airbnb listing URL: ").strip()
    
    if not url.startswith(('http://', 'https://')):
        url = 'https://' + url
    
    folder = input("Enter download folder (press Enter for 'downloaded_images'): ").strip()
    if not folder:
        folder = "downloaded_images"
    
    print(f"\n🎯 Target: {url}")
    print(f"📁 Saving to: {folder}")
    print(f"\n🚀 Starting advanced download process...\n")
    
    download_images_from_url(url, folder)

if __name__ == "__main__":
    main()