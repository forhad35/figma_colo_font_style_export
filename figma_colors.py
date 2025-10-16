import requests

# ===== CONFIGURATION =====
FIGMA_TOKEN = "YOUR FIGMA_TOKEN"
FILE_KEY = "FILE_KEY"

OUTPUT_FILE = 'assets/color/colors.xml'
# ========================

headers = {
    "X-Figma-Token": FIGMA_TOKEN
}

# Get Figma file JSON
url = f"https://api.figma.com/v1/files/{FILE_KEY}"
response = requests.get(url, headers=headers).json()

colors = set()

def rgb_to_hex(r, g, b):
    """Convert Figma RGB (0-1 range) to hex string without # and without alpha."""
    return "{:02X}{:02X}{:02X}".format(round(r*255), round(g*255), round(b*255))

def parse_node(node):
    # Check fills
    if "fills" in node:
        for fill in node["fills"]:
            if fill["type"] == "SOLID":
                color = fill["color"]
                hex_code = rgb_to_hex(color["r"], color["g"], color["b"])
                # Add #FF prefix for full opacity like in your clipboard code
                modifyData = f'<color name="c{hex_code[1:]}">#FF{hex_code[1:]}</color>'
                colors.add(modifyData)
    # Recursively parse children
    if "children" in node:
        for child in node["children"]:
            parse_node(child)

parse_node(response["document"])

# Read existing lines to avoid duplicates
existing_lines = set()
try:
    with open(OUTPUT_FILE, 'r') as f:
        for line in f:
            existing_lines.add(line.strip())
except FileNotFoundError:
    pass

# Append new colors to colors.xml
with open(OUTPUT_FILE, 'a') as f:
    for color_line in colors:
        if color_line not in existing_lines:
            f.write(color_line + '\n')
            print(f"Added new color: {color_line}")
        else:
            print(f"Color already exists, skipping: {color_line}")

print("✅ All colors from Figma file saved to colors.xml")
