with open('data/zomato_debug.html', 'r', encoding='utf-8') as f:
    html = f.read()

import re

# Find all hrefs
links = re.findall(r'href="(/indore/[^"]+)"', html)
print("LINKS FOUND:")
for l in list(set(links))[:15]:
    print(l)

print("\nALL HREF PATTERNS:")
all_hrefs = re.findall(r'href="([^"]{5,50})"', html)
unique = list(set(all_hrefs))[:20]
for h in unique:
    print(h)