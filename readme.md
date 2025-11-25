````markdown
# 🏠 Airbnb Image Downloader

A powerful Python tool that automatically downloads high-quality images from any Airbnb listing. Built to handle modern JavaScript-heavy websites with lazy loading and dynamic content.

![Python](https://img.shields.io/badge/Python-3.8%2B-blue)
![Selenium](https://img.shields.io/badge/Selenium-4.10%2B-orange)
![License](https://img.shields.io/badge/License-MIT-green)

## ✨ Features

- 🖼️ **Downloads high-quality images** from Airbnb listings
- 🚀 **Handles lazy loading** with intelligent scrolling
- 🤖 **Automates real browsers** using Selenium WebDriver
- 🎯 **Smart filtering** excludes icons and thumbnails
- 🔍 **Multiple source detection** (HTML, JSON-LD, CSS backgrounds)
- 📁 **Organized downloads** with proper file naming
- ⚡ **Respectful scraping** with built-in delays

## 📋 Requirements

- Python 3.8+
- Google Chrome browser
- Internet connection

## 🛠️ Installation

1. **Clone the repository**
   ```bash
   git clone https://github.com/yourusername/airbnb-image-downloader.git
   cd airbnb-image-downloader
   ```
````

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Run the script**
   ```bash
   python airbnb_downloader.py
   ```

## 🚀 Quick Start

```python
from airbnb_downloader import download_images_from_url

# Download images from an Airbnb listing
download_images_from_url(
    "https://www.airbnb.com/rooms/123456789",
    download_folder="my_airbnb_images"
)
```

Or use the interactive mode:

```bash
python airbnb_downloader.py
```

## 📖 Usage

### Command Line Interface

```bash
# Basic usage
python airbnb_downloader.py

# With custom folder
python airbnb_downloader.py --url "https://airbnb.com/rooms/..." --folder "downloads"

# Silent mode (no interactive prompts)
python airbnb_downloader.py --url "https://airbnb.com/rooms/..." --folder "downloads" --silent
```

### Python Module

```python
from airbnb_downloader import download_images_from_url

# Download to default folder
download_images_from_url("https://www.airbnb.com/rooms/123456789")

# Download to custom folder
download_images_from_url(
    "https://www.airbnb.com/rooms/123456789",
    download_folder="property_images"
)
```

## 🏗️ How It Works

### 1. **Browser Automation**

- Uses Selenium to control Chrome browser
- Mimics real user behavior
- Handles JavaScript rendering

### 2. **Intelligent Scrolling**

```python
# Scrolls page multiple times to trigger lazy loading
for i in range(8):
    driver.execute_script("window.scrollTo(0, document.body.scrollHeight)")
    time.sleep(2)
```

### 3. **Multi-Source Image Detection**

- `<img>` tags with various attributes (`src`, `data-src`, `data-lazy-src`)
- `<picture>` elements with multiple quality versions
- CSS background images
- JSON-LD structured data
- Open Graph meta tags

### 4. **Quality Filtering**

```python
# Skip icons and small images
if any(icon in url for icon in ['/icon', '/favicon', '/logo']):
    continue
# Prioritize high-quality versions
if any(quality in url for quality in ['large', 'original', 'high_res']):
    prioritized_urls.append(url)
```

## 📁 Project Structure

```
airbnb-image-downloader/
├── airbnb_downloader.py     # Main script
├── requirements.txt         # Dependencies
├── README.md               # This file
└── examples/               # Usage examples
    ├── basic_usage.py
    └── advanced_usage.py
```

## 🔧 Configuration

The script automatically:

- Creates download folders if they don't exist
- Handles relative URLs and converts them to absolute
- Prevents duplicate downloads
- Includes delays to be respectful to servers
- Validates images before saving

## ⚠️ Important Notes

- **Legal Use**: Only use on listings you have permission to access
- **Rate Limiting**: Built-in delays to avoid overwhelming servers
- **Chrome Requirement**: Google Chrome must be installed
- **Internet Connection**: Required for browser automation

## 🐛 Troubleshooting

### Common Issues

1. **Chrome not found**

   ```bash
   # Install Google Chrome
   # On Windows: Download from google.com/chrome
   # On macOS: brew install --cask google-chrome
   # On Linux: sudo apt install google-chrome-stable
   ```

2. **WebDriver issues**

   ```bash
   # webdriver-manager should handle this automatically
   pip install --upgrade webdriver-manager
   ```

3. **No images found**
   - Check if the listing URL is correct
   - Verify the listing is publicly accessible
   - Try with a different user agent

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the project
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Selenium](https://www.selenium.dev/) for browser automation
- [Beautiful Soup](https://www.crummy.com/software/BeautifulSoup/) for HTML parsing
- [Requests](https://docs.python-requests.org/) for HTTP handling

## ⚖️ Disclaimer

This tool is for educational and personal use only. Users are responsible for complying with Airbnb's Terms of Service and applicable laws. The developers are not responsible for any misuse of this software.

---

**⭐ If you find this project useful, please give it a star on GitHub!**

````

## Additional files you might want to create:

### `.gitignore`
```gitignore
# Downloaded images
downloaded_images/
my_airbnb_images/
property_images/

# Python
__pycache__/
*.py[cod]
*$py.class
*.so
.Python
build/
develop-eggs/
dist/
downloads/
eggs/
.eggs/
lib/
lib64/
parts/
sdist/
var/
wheels/
*.egg-info/
.installed.cfg
*.egg

# Virtual environments
venv/
env/
.venv/

# IDE
.vscode/
.idea/
*.swp
*.swo

# OS
.DS_Store
Thumbs.db
````

### `LICENSE`

```text
MIT License

Copyright (c) 2024 Your Name

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
