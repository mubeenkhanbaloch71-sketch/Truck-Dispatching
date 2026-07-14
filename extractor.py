import os
import re
import base64
import mimetypes
from bs4 import BeautifulSoup
import shutil

# ==========================
# Configuration
# ==========================
def extract_css_images(css_text, image_folder):
    pattern = r'url\(["\']?(data:image/[^"\')]+)["\']?\)'

    image_index = 0

    def replace(match):
        nonlocal image_index

        data_uri = match.group(1)

        try:
            header, encoded = data_uri.split(",", 1)

            mime = header.split(";")[0].replace("data:", "")

            ext = mimetypes.guess_extension(mime)

            if ext is None:
                ext = ".png"

            filename = f"css_image_{image_index}{ext}"

            filepath = os.path.join(image_folder, filename)

            with open(filepath, "wb") as f:
                f.write(base64.b64decode(encoded))

            image_index += 1

            return f'url("../images/{filename}")'

        except Exception:
            return match.group(0)

    new_css = re.sub(pattern, replace, css_text)

    return new_css, image_index

# ==============
def extract_fonts(css_text, font_folder):

    pattern = r'url\(["\']?(data:font/[^"\')]+|data:application/font-woff[^"\')]+)["\']?\)'

    font_index = 0

    def replace(match):

        nonlocal font_index

        data_uri = match.group(1)

        try:

            header, encoded = data_uri.split(",", 1)

            mime = header.split(";")[0].replace("data:", "")

            ext = mimetypes.guess_extension(mime)

            if ext is None:

                if "woff2" in mime:
                    ext = ".woff2"

                elif "woff" in mime:
                    ext = ".woff"

                elif "truetype" in mime:
                    ext = ".ttf"

                elif "opentype" in mime:
                    ext = ".otf"

                else:
                    ext = ".bin"

            filename = f"font_{font_index}{ext}"

            filepath = os.path.join(font_folder, filename)

            with open(filepath, "wb") as f:
                f.write(base64.b64decode(encoded))

            font_index += 1

            return f'url("../fonts/{filename}")'

        except Exception:
            return match.group(0)

    css_text = re.sub(pattern, replace, css_text)

    return css_text, font_index

INPUT_FILE = "website.html"      # Rename your downloaded file to website.html
OUTPUT_DIR = "Separated_Project"

# ==========================
# Create folders
# ==========================

folders = [
    OUTPUT_DIR,
    os.path.join(OUTPUT_DIR, "css"),
    os.path.join(OUTPUT_DIR, "js"),
    os.path.join(OUTPUT_DIR, "images"),
    os.path.join(OUTPUT_DIR, "fonts"),
    os.path.join(OUTPUT_DIR, "assets"),
]

for folder in folders:
    os.makedirs(folder, exist_ok=True)

print("Folders created.")

# ==========================
# Read HTML
# ==========================

with open(INPUT_FILE, "r", encoding="utf-8", errors="ignore") as f:
    html = f.read()

print("HTML loaded.")

soup = BeautifulSoup(html, "html.parser")
# ==========================
# Extract Base64 Images
# ==========================

image_count = 0

for img in soup.find_all("img"):

    src = img.get("src", "")

    if not src.startswith("data:image"):
        continue

    try:

        header, data = src.split(",", 1)

        mime = header.split(";")[0].replace("data:", "")

        ext = mimetypes.guess_extension(mime)

        if ext is None:
            ext = ".png"

        filename = f"image_{image_count}{ext}"

        image_path = os.path.join(
            OUTPUT_DIR,
            "images",
            filename
        )

        with open(image_path, "wb") as f:
            f.write(base64.b64decode(data))

        img["src"] = f"images/{filename}"

        image_count += 1

    except Exception as e:
        print("Image skipped:", e)

print(f"{image_count} images extracted.")

# ==========================
# Extract CSS
# ==========================

css_content = ""

styles = soup.find_all("style")

for style in styles:
    if style.string:
        css_content += style.string + "\n\n"
    else:
        css_content += style.get_text() + "\n\n"

# Save CSS

css_file = os.path.join(OUTPUT_DIR, "css", "style.css")

new_css, total_css_images = extract_css_images(
    css_content,
    os.path.join(OUTPUT_DIR, "images")
)

new_css, total_fonts = extract_fonts(
    new_css,
    os.path.join(OUTPUT_DIR, "fonts")
)

with open(css_file, "w", encoding="utf-8") as f:
    f.write(new_css)

print(f"{total_fonts} fonts extracted.")

# Remove style tags from HTML

for style in styles:
    style.decompose()

print("CSS extracted.")

# ==========================
# Extract JavaScript
# ==========================

js_content = ""

scripts = soup.find_all("script")

for script in scripts:

    # Ignore external JS files
    if script.get("src"):
        continue

    if script.string:
        js_content += script.string + "\n\n"
    else:
        js_content += script.get_text() + "\n\n"

# Save JS

js_file = os.path.join(OUTPUT_DIR, "js", "script.js")

with open(js_file, "w", encoding="utf-8") as f:
    f.write(js_content)

# Remove only inline JS

for script in scripts:
    if not script.get("src"):
        script.decompose()

print("JavaScript extracted.")

# ==========================
# Add CSS links
# ==========================

if soup.head:

    link = soup.new_tag(
        "link",
        rel="stylesheet",
        href="css/style.css"
    )

    soup.head.append(link)

# ==========================
# Add JS link
# ==========================

if soup.body:

    tag = soup.new_tag(
        "script",
        src="js/script.js"
    )

    soup.body.append(tag)

# ==========================
# Save HTML
# ==========================

output_html = os.path.join(OUTPUT_DIR, "index.html")

with open(output_html, "w", encoding="utf-8") as f:
    f.write(str(soup))

print()

print("SUCCESS")
print("index.html created.")
print("Location:", output_html)

# ==========================
# Create README
# ==========================

readme_path = os.path.join(OUTPUT_DIR, "README.txt")

with open(readme_path, "w", encoding="utf-8") as f:
    f.write("Website Extraction Report\n")
    f.write("=" * 40 + "\n\n")

    f.write(f"HTML file: index.html\n")
    f.write(f"CSS file: css/style.css\n")
    f.write(f"JavaScript file: js/script.js\n\n")

    f.write(f"HTML images extracted: {image_count}\n")
    f.write(f"CSS images extracted: {total_css_images}\n")
    f.write(f"Fonts extracted: {total_fonts}\n")

print("README created.")

# ==========================
# Create ZIP
# ==========================

zip_name = "Separated_Project"

shutil.make_archive(zip_name, "zip", OUTPUT_DIR)

print("ZIP archive created:", zip_name + ".zip")