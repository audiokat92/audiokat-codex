import os
from openai import OpenAI
import time

# --- CONFIGURATION ---
LM_STUDIO_URL = "http://localhost:1234/v1"
MODEL_ID = "meta-llama-Llama-3.1-8B-Instruct-GGUF" 
client = OpenAI(base_url=LM_STUDIO_URL, api_key="lm-studio")
INPUT_DIR = "Site_Code_Output" # Where the templates are located
INPUT_DATA_DIR = "Encyclopedia_Output" # Where the raw MD files are located
FINAL_OUTPUT_FILE = "final_site_ready_to_deploy.html"

# --- UTILITY: Load Template Content ---
def load_template_content(filepath):
    """Loads content from a template file created in Phase B."""
    try:
        with open(os.path.join(INPUT_DIR, filepath), 'r', encoding='utf-8') as f:
            return f.read()
    except FileNotFoundError:
        return f"// ERROR: File not found: {filepath}. Check Phase B output."

# --- GATHERING ALL ASSETS ---
html_structure = load_template_content("index.html")
card_template = load_template_content("item_card_template.html")
# We don't load JSON, we just point to the raw MD files

# --- THE FINAL TASK ---
print("🤖 STARTING FINAL INTEGRATOR AGENT (Pivoting to Markdown Rendering)")

# List all raw Markdown files to embed in the script as the data source
raw_md_files = [f for f in os.listdir(INPUT_DATA_DIR) if f.endswith('.md')]

# Generate a prompt that explains the pivot
final_integration_prompt = f"""
You are an expert Full Stack Developer. The previous data extraction failed, so we must pivot. Your final task is to write one complete, functional HTML file.

### INSTRUCTIONS:
1.  **HTML Structure:** Use the provided INDEX_HTML_STRUCTURE as the base.
2.  **CSS:** Ensure the Tailwind CSS CDN is linked in the <head>.
3.  **Data Source (CRITICAL):** Do NOT use JSON. Embed a JavaScript array named 'RAW_GUIDE_PATHS' containing the file paths of ALL the Markdown guides.
    
    RAW_GUIDE_PATHS = {json.dumps(raw_md_files)}
    
4.  **JavaScript Logic:** Write a robust JavaScript function that does the following:
    * It defines the CARD_TEMPLATE as a JavaScript string.
    * It loops through the RAW_GUIDE_PATHS array.
    * For each path, it uses the path to create a clean title and summary (e.g., path 'D2_Raid_SalvationsEdge.md' becomes title 'Salvations Edge Raid').
    * It dynamically fills the CARD_TEMPLATE with this derived title/summary.
    * It appends the completed card HTML to the 'content-container' div.
    
    This creates the navigation/card view. The actual content rendering is a future step.

5.  **Output:** Output ONLY the final, complete, and functional HTML code.

### ASSETS TO INTEGRATE:

--- INDEX_HTML_STRUCTURE ---
{html_structure}

--- CARD_TEMPLATE ---
{card_template}
"""

# ... (API call execution block is the same as before) ...
try:
    print(f"   ⚙️ Calling LLM to integrate all files and write final JavaScript logic...")
    
    completion = client.chat.completions.create(
        model=MODEL_ID,
        messages=[
            {"role": "system", "content": "You are a JavaScript and HTML integration expert. You combine code blocks perfectly into a single, clean, functional file."},
            {"role": "user", "content": final_integration_prompt}
        ],
        temperature=0.2, # Very low temp for reliable code generation
        max_tokens=4096, 
    )
    
    final_html = completion.choices[0].message.content
    final_html = final_html.replace("```html", "").replace("```", "").strip()

    with open(FINAL_OUTPUT_FILE, "w", encoding="utf-8") as f:
        f.write(final_html)
    
    print(f"\n   ✅ SUCCESS! The final, single, ready-to-deploy site is saved to: {FINAL_OUTPUT_FILE}")

except Exception as e:
    print(f"   ❌ ERROR during final integration: {e}")
    print("ACTION: Ensure developer_agent.py successfully generated index.html and item_card_template.html.")

print("\n--- DEPLOYMENT PREPARATION COMPLETE ---")