import urllib.request
import xml.etree.ElementTree as ET
from flask import Flask, jsonify, render_template, request

app = Flask(__name__)

# In-memory cache for release notes
cached_notes = None

def fetch_release_notes():
    url = "https://docs.cloud.google.com/feeds/bigquery-release-notes.xml"
    # Provide a standard User-Agent header
    headers = {'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko)'}
    req = urllib.request.Request(url, headers=headers)
    
    with urllib.request.urlopen(req) as response:
        xml_data = response.read()
        
    root = ET.fromstring(xml_data)
    ns = {'atom': 'http://www.w3.org/2005/Atom'}
    
    entries = []
    for entry in root.findall('atom:entry', ns):
        # Extract ID
        id_node = entry.find('atom:id', ns)
        entry_id = id_node.text if id_node is not None else ""
        
        # Extract Title (which represents the date string of the release note day)
        title_node = entry.find('atom:title', ns)
        title = title_node.text if title_node is not None else ""
        
        # Extract Updated timestamp
        updated_node = entry.find('atom:updated', ns)
        updated = updated_node.text if updated_node is not None else ""
        
        # Extract Content HTML
        content_node = entry.find('atom:content', ns)
        content = content_node.text if content_node is not None else ""
        
        # Extract Link href
        link_node = entry.find('atom:link', ns)
        link = link_node.attrib.get('href', '') if link_node is not None else ""
        
        entries.append({
            "id": entry_id,
            "title": title,
            "updated": updated,
            "content": content,
            "link": link
        })
    return entries

@app.route('/')
def index():
    """Render the main single-page dashboard."""
    return render_template('index.html')

@app.route('/api/release-notes')
def get_release_notes():
    """API endpoint to get the list of release notes (supports cached vs fresh fetch)."""
    global cached_notes
    force_refresh = request.args.get('refresh', 'false').lower() == 'true'
    
    if cached_notes is None or force_refresh:
        try:
            cached_notes = fetch_release_notes()
            print("Successfully fetched release notes from feed.")
        except Exception as e:
            print(f"Error fetching notes: {e}")
            return jsonify({"error": f"Failed to fetch release notes: {str(e)}"}), 500
            
    return jsonify(cached_notes)

if __name__ == '__main__':
    # Run locally on port 5001 to avoid default MacOS AirPlay conflicts on 5000
    app.run(debug=True, port=5001)
