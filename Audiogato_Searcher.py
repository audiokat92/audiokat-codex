import os
import requests
import time
import re
from openai import OpenAI

# ==============================================================================
# 1. CONFIGURATION
# ==============================================================================

# PASTE YOUR JINA KEY HERE (Get it from https://jina.ai/)
# NOTE: Using the key you provided in the previous message.
JINA_API_KEY = "jina_53f5f23599f74692b701b110506f4d5cexUfKgLY6WsUuDnjeAUopQRmKJXY"

# LM Studio Configuration
LM_STUDIO_URL = "http://localhost:1234/v1"
MODEL_ID = "meta-llama-Llama-3.1-8B-Instruct-GGUF" # Matches your loaded model

# Folder to save your encyclopedia entries
OUTPUT_FOLDER = "Encyclopedia_Output"

# ==============================================================================
# 2. THE MEGA-TASK LIST (MAXIMUM DETAIL - 49 Focused Tasks)
# ==============================================================================
tasks = [
    # --------------------------------------------------------------------------
    # GAME 1: ONCE HUMAN (The Survival Manual)
    # --------------------------------------------------------------------------
    
    # SCENARIOS & BASICS (Split into 3 for Max Detail)
    {"topic": "Once Human Way of Winter Thermal Tower Construction, Upgrades, and Chaosium Fuel Guide", "filename": "OH_Scenario_ThermalTower.md"},
    {"topic": "Once Human Way of Winter Best Armor and Weapon Builds for Cold Resistance and Damage", "filename": "OH_Build_ColdResistance.md"},
    {"topic": "Once Human Way of Winter Best Recipes and Food Buffs for Cold Environment Survival", "filename": "OH_Food_ColdSurvival.md"},
    {"topic": "Once Human Way of Winter Best Recipes and Food Buffs for Hot Environment Survival", "filename": "OH_Food_HotSurvival.md"},
    {"topic": "Once Human Manibus Scenario Phase Breakdown and Goals", "filename": "OH_Scenario_Manibus.md"},
    {"topic": "Once Human Deviation S.C.P. Scenario Guide (Survive, Capture, Preserve)", "filename": "OH_Scenario_SCP.md"},
    {"topic": "Once Human Prismverse Scenario PvP Faction Guide", "filename": "OH_Scenario_Prismverse.md"},
    
    # META BUILDS
    {"topic": "Once Human Best Shrapnel Build SOCR Last Valor Guide", "filename": "OH_Build_Shrapnel.md"},
    {"topic": "Once Human Best Frost Vortex Build Icy Rain and Kamarotov", "filename": "OH_Build_FrostVortex.md"},
    {"topic": "Once Human Best Power Surge Build Outer Space and corrosion", "filename": "OH_Build_PowerSurge.md"},
    {"topic": "Once Human Best Burn Build KAM Abyss Glance", "filename": "OH_Build_Burn.md"},
    {"topic": "Once Human Unstable Bomber Build Jaws Pistol Guide", "filename": "OH_Build_Bomber.md"},

    # FARMING & LOCATIONS
    {"topic": "Once Human Acid Farming Routes and AFK Acid Farm Setup", "filename": "OH_Farm_Acid.md"},
    {"topic": "Once Human Stardust Source Farming Best Locations", "filename": "OH_Farm_Stardust.md"},
    {"topic": "Once Human Premium Fuel Farming Run Blackfell", "filename": "OH_Farm_Fuel.md"},
    {"topic": "Once Human Silver and Gold Ore Locations Map Guide", "filename": "OH_Farm_PreciousMetals.md"},
    {"topic": "Once Human All High Tier Wood and Ore Locations (Tungsten, Aluminum)", "filename": "OH_Farm_Resources.md"},

    # DEVIATIONS
    {"topic": "Once Human All Combat Deviations Locations and Abilities Guide", "filename": "OH_Deviations_Combat.md"},
    {"topic": "Once Human All Territory Deviations for Farming and Mining", "filename": "OH_Deviations_Territory.md"},
    {"topic": "Once Human Shiny Deviations Guide and How to Catch", "filename": "OH_Deviations_Shiny.md"},

    # DUNGEONS & BOSSES (Split into 4 for Max Detail)
    {"topic": "Once Human Securement Silo EX1 PSI THETA PHI Hard Mode Guides", "filename": "OH_Dungeons_Silos.md"},
    {"topic": "Once Human Lea Research Lab Solo and Team Guide", "filename": "OH_Dungeon_LEA_Lab.md"},
    {"topic": "Once Human Monolith Boss: Treant Weakness, Strategy, and Drop Pool Guide", "filename": "OH_Boss_Treant.md"},
    {"topic": "Once Human Monolith Boss: Arachsiam Attack Patterns, Positioning, and Loot", "filename": "OH_Boss_Arachsiam.md"},
    {"topic": "Once Human Monolith Boss: Rabizex Phase Breakdown and Solo Guide", "filename": "OH_Boss_Rabizex.md"},
    {"topic": "Once Human Monolith Boss: Shadow Hound Mechanics and Elemental Weakness", "filename": "OH_Boss_ShadowHound.md"},

    # --------------------------------------------------------------------------
    # GAME 2: DESTINY 2 (The Guardian's Codex)
    # --------------------------------------------------------------------------
    
    # NEW EXPANSION CONTENT (Renegades missions and lore)
    {"topic": "Destiny 2 Renegades Expansion Full Story Campaign and Lawless Frontier Guide", "filename": "D2_Expansion_Renegades.md"},
    {"topic": "Destiny 2 New Renegades Exotic Mission Guide and Service of Luzaku quest", "filename": "D2_Mission_RenegadesExotic.md"},
    
    # CURRENT SEASON / EPISODE
    {"topic": "Destiny 2 Episode Revenant Mechanics and Loot Guide", "filename": "D2_Episode_Revenant.md"},
    {"topic": "Destiny 2 Episode Echoes Activities and Vex Enigma Guide", "filename": "D2_Episode_Echoes.md"},

    # SUBCLASS META
    {"topic": "Destiny 2 Prismatic Hunter Build Liar's Handshake and Celestial Nighthawk", "filename": "D2_Build_PrismaticHunter.md"},
    {"topic": "Destiny 2 Prismatic Warlock Build Getaway Artist and Bleak Watcher", "filename": "D2_Build_PrismaticWarlock.md"},
    {"topic": "Destiny 2 Prismatic Titan Build Consecration and Hazardous Propulsion", "filename": "D2_Build_PrismaticTitan.md"},
    {"topic": "Destiny 2 Solar Warlock Well of Radiance Support Build Guide", "filename": "D2_Build_SolarSupport.md"},

    # ENDGAME ACTIVITIES (Salvation's Edge Split into 3 for Max Detail)
    {"topic": "Destiny 2 Salvation's Edge Raid: The Pantheon Encounter Full Guide", "filename": "D2_Raid_Pantheon.md"},
    {"topic": "Destiny 2 Salvation's Edge Raid: Second & Third Encounter Mechanics Guide", "filename": "D2_Raid_MidEncounters.md"},
    {"topic": "Destiny 2 Salvation's Edge Raid: Final Boss Guide (The Witness) and Loadouts", "filename": "D2_Raid_FinalBoss.md"},
    {"topic": "Destiny 2 Vesper's Host Dungeon Guide and Ice Breaker Drop", "filename": "D2_Dungeon_VespersHost.md"},
    {"topic": "Destiny 2 Warlord's Ruin Dungeon Guide and Buried Bloodline", "filename": "D2_Dungeon_WarlordsRuin.md"},
    {"topic": "Destiny 2 Grandmaster Nightfall Rotation and Adept Weapons Season 28", "filename": "D2_Activity_GM_Nightfall.md"},

    # EXOTICS & GOD ROLLS
    {"topic": "Destiny 2 Khvostov 7G-0X Exotic Quest Steps Guide", "filename": "D2_Exotic_Khvostov.md"},
    {"topic": "Destiny 2 Still Hunt Sniper Rifle Guide and DPS Meta", "filename": "D2_Exotic_StillHunt.md"},
    {"topic": "Destiny 2 Microcosm Trace Rifle Quest and Usage", "filename": "D2_Exotic_Microcosm.md"},
    {"topic": "Destiny 2 Dual Destiny Mission Guide Exotic Class Items", "filename": "D2_Exotic_ClassItems.md"},
    {"topic": "Destiny 2 Choir of One Exotic Auto Rifle Secrets and Catalysts", "filename": "D2_Exotic_ChoirOfOne.md"},
    {"topic": "Destiny 2 Praxic Blade Exotic Sword Quest and God Rolls", "filename": "D2_Exotic_PraxicBlade.md"},
    {"topic": "Destiny 2 Heirloom Combat Bow Guide and Catalyst", "filename": "D2_Exotic_Heirloom.md"},

    # LORE & STORY
    {"topic": "Destiny 2 The Final Shape Lore Summary The Witness and The Pale Heart", "filename": "D2_Lore_FinalShape.md"},
    {"topic": "Destiny 2 10th Anniversary Title Legend Guide", "filename": "D2_Guide_LegendTitle.md"},
]

# (The rest of the script remains the same)

# ==============================================================================
# 3. THE "BRAIN" (Jina Search + LLM Processing)
# ==============================================================================

# Ensure output directory exists
if not os.path.exists(OUTPUT_FOLDER):
    os.makedirs(OUTPUT_FOLDER)

client = OpenAI(base_url=LM_STUDIO_URL, api_key="lm-studio")

def clean_filename(filename):
    return re.sub(r'[\\/*?:"<>|]', "", filename)

def fetch_jina_knowledge(query):
    """
    Uses Jina 'Reader' API to turn a search query into clean Markdown content 
    that the LLM can read.
    """
    print(f"    🔎 [Jina] Scanning the web for: '{query}'...")
    
    # We use the 'search' endpoint of Jina Reader for better RAG context
    url = f"https://s.jina.ai/?q={query}"
    
    headers = {
        "Authorization": f"Bearer {JINA_API_KEY}",
        "X-With-Links-Summary": "true" # Asking Jina to be concise but link-heavy
    }
    
    try:
        response = requests.get(url, headers=headers, timeout=30)
        if response.status_code == 200:
            # Truncating to ~12,000 characters to leave room for the model's output
            return response.text[:12000] 
        else:
            print(f"    ⚠️ [Jina] Search failed (Status {response.status_code}).")
            return "No web results available. Rely on internal knowledge."
    except Exception as e:
        print(f"    ⚠️ [Jina] Connection error: {e}")
        return "Search error. Rely on internal knowledge."

def generate_encyclopedia_entry(task):
    topic = task['topic']
    filename = os.path.join(OUTPUT_FOLDER, task['filename'])
    
    print(f"\n--- 🚀 PROCESSING TASK: {topic} ---")
    
    # 1. GET DATA
    web_context = fetch_jina_knowledge(topic)
    
    # 2. DEFINE PROMPTS
    # AGGRESSIVE PROMPT: We force the model into "Chief Editor" mode demanding long output
    system_prompt = """
You are a master technical writer and game theory educator. Your task is to write a single, definitive, long-form guide in pure Markdown format. 
The guide MUST be exhaustive, exceeding 1500 words, and MUST include structured, educational elements such as:
1. **Theory/Mechanics Explained (H2)**
2. **Step-by-Step Implementation Guide (H2)**
3. **Statistical Data Tables (Markdown format)**
4. **Best Practices and Advanced Tips (H3)**
5. **Clear Headings (H2/H3) and Bulleted Lists.**

**CRITICAL RULE: ALL STATS, MATERIALS, QUANTITIES, AND STEP-BY-STEP REQUIREMENTS MUST BE DRAWN DIRECTLY AND VERBATIM FROM THE PROVIDED SEARCH CONTEXT. IF A SPECIFIC DETAIL IS NOT FOUND, YOU MUST STATE IT IS "UNKNOWN" OR "VARIABLE" RATHER THAN INVENTING GENERIC PLACEHOLDERS like 'Material A' or 'Buff Name'.**

Ensure the guide is written from an objective, professional, and educational standpoint, leveraging all provided web context. Output ONLY the complete Markdown content, nothing else.
"""
    
    user_prompt = (
        f"**TOPIC:** {topic} Full Guide Tutorial Best Practices\n\n"
        f"**SEARCH CONTEXT (Real-Time Data):**\n{web_context}\n\n"
        f"**INSTRUCTIONS:**\n"
        f"Using the context above, write a complete guide on '{topic}'. "
        f"Include stats, locations, steps, and tips where applicable. "
        f"If the context contains tables or lists, format them nicely in Markdown."
    )

    # 3. GENERATE
    try:
        start_time = time.time()
        completion = client.chat.completions.create(
            model=MODEL_ID,
            messages=[
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt}
            ],
            temperature=0.6,
            max_tokens=8192, # CRITICAL: Allowing massive output from the model
        )
        
        content = completion.choices[0].message.content
        duration = time.time() - start_time
        
        # 4. SAVE
        with open(filename, "w", encoding="utf-8") as f:
            f.write(content)
            
        print(f"    ✅ [Saved] {filename} (Generated in {duration:.1f}s)")
        
    except Exception as e:
        print(f"    ❌ [Error] Failed to generate {filename}: {e}")

# ==============================================================================
# 4. EXECUTION LOOP
# ==============================================================================
print(f"🤖 STARTING OVERNIGHT AGENT v2.0 (Llama 3.1 Edition)")
print(f"📚 Total Tasks: {len(tasks)}")
print(f"💾 Saving to: /{OUTPUT_FOLDER}\n")

for i, task in enumerate(tasks):
    print(f"[{i+1}/{len(tasks)}]", end=" ")
    generate_encyclopedia_entry(task)
    # Sleep briefly to respect API rate limits and keep your GPU cool
    time.sleep(3)

print("\n🎉 ALL TASKS COMPLETED. Check your Encyclopedia_Output folder for deep, fresh guides!")