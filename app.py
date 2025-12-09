import streamlit as st
from typing import List, Dict, Tuple
import re

st.set_page_config(page_title="AI Mood Palette Generator", layout="wide")

# ------------------------------
# Lexicon: map Chinese/English mood words → mood categories
# ------------------------------
MOOD_LEXICON: Dict[str, str] = {
    # calm
    "calm":"calm","serene":"calm","quiet":"calm","peaceful":"calm",
    "平静":"calm","冷静":"calm","克制":"calm","宁静":"calm",

    # happy
    "happy":"happy","cheerful":"happy","sunny":"happy","bright":"happy",
    "明快":"happy","愉悦":"happy","开心":"happy","活泼":"happy","快乐":"happy",

    # sad
    "sad":"sad","blue":"sad","melancholy":"sad","lonely":"sad",
    "忧郁":"sad","孤独":"sad","落寞":"sad","伤感":"sad",

    # romantic
    "romantic":"romantic","tender":"romantic","lovely":"romantic","sweet":"romantic",
    "浪漫":"romantic","温柔":"romantic","柔和":"romantic","甜美":"romantic",

    # energetic
    "energetic":"energetic","vivid":"energetic","power":"energetic","strong":"energetic",
    "热烈":"energetic","张扬":"energetic","强烈":"energetic","能量":"energetic","高饱和":"energetic",

    # dreamy
    "dreamy":"dreamy","hazy":"dreamy","airy":"dreamy","pastel":"dreamy",
    "梦幻":"dreamy","朦胧":"dreamy","空灵":"dreamy","轻盈":"dreamy",

    # dark
    "dark":"dark","mysterious":"dark","noir":"dark","deep":"dark",
    "暗黑":"dark","神秘":"dark","冷酷":"dark","深邃":"dark","暗色":"dark",

    # elegant
    "elegant":"elegant","classy":"elegant","luxury":"elegant",
    "高级":"elegant","优雅":"elegant","精致":"elegant",

    # fresh
    "fresh":"fresh","natural":"fresh","mint":"fresh",
    "清新":"fresh","自然":"fresh","治愈":"fresh","森林":"fresh",

    # nostalgic
    "nostalgic":"nostalgic","retro":"nostalgic","vintage":"nostalgic",
    "复古":"nostalgic","怀旧":"nostalgic","胶片":"nostalgic","颗粒":"nostalgic",
}

# Modifiers: brightness/contrast direction
BRIGHT_WORDS = {"bright","light","明亮","高光","亮"}
DARK_WORDS   = {"dark","dim","阴影","压低","暗"}
SOFT_WORDS   = {"soft","gentle","pastel","柔和","轻柔"}
SHARP_WORDS  = {"sharp","contrast","strong contrast","强对比","锐利"}

# ------------------------------
# Base color palettes (5 HEX colors)
# ------------------------------
BASE_PALETTES: Dict[str, List[str]] = {
    "calm":     ["#5B7083","#8DA2B3","#C2D1D9","#E6EEF2","#1F2A33"],
    "happy":    ["#FFD166","#FFE39A","#FF8C42","#FFEEDD","#2A2A2A"],
    "sad":      ["#2F3E46","#354F52","#52796F","#84A98C","#CAD2C5"],
    "romantic": ["#F6CEDB","#F3DDF1","#E7C5FF","#EED1C2","#3A2E39"],
    "energetic":["#FF3366","#FF7A00","#FFD100","#00C2FF","#121212"],
    "dreamy":   ["#E4E8FF","#EEDBFF","#F6E9FF","#D9FFF1","#2A2633"],
    "dark":     ["#0E0E10","#1C1C22","#2A2A33","#444655","#B39D7A"],
    "elegant":  ["#111111","#2B2B2B","#6C6C6C","#C5C5C5","#F2F2F2"],
    "fresh":    ["#D1F3E0","#B8EBD6","#9FE3CC","#7FD4BE","#23403A"],
    "nostalgic":["#3E2F2B","#6B4E45","#A67C6B","#D9BCA3","#EFE3D6"],
}

# Mood descriptions
MOOD_COPY: Dict[str, str] = {
    "calm":"Calm, minimal, clean balance. Works well with natural light and muted compositions.",
    "happy":"Bright, cheerful, energetic. Great for lifestyle and summer themes.",
    "sad":"Cool, low-saturation, introspective. Works with indoor natural light.",
    "romantic":"Soft, sweet, hazy. Perfect for portraits and date themes.",
    "energetic":"High saturation, high energy. Suitable for stage, sports, bold posters.",
    "dreamy":"Light, airy, pastel atmospheres. Great for youth and fantasy moods.",
    "dark":"Deep, noir, mysterious. Works well with dramatic lighting.",
    "elegant":"Clean, refined, monochrome sophistication. Ideal for fashion/brand visuals.",
    "fresh":"Natural, refreshing, healing. Good for outdoor lifestyle shoots.",
    "nostalgic":"Retro, film-like, warm grain. Great for storytelling and memory themes.",
}

# ------------------------------
# Text → mood analysis
# ------------------------------
def analyze_text(text: str) -> Tuple[str, Dict[str,int], Dict[str,bool]]:
    t = (text or "").lower()
    scores = {mood: 0 for mood in BASE_PALETTES.keys()}
    for k, mood in MOOD_LEXICON.items():
        if k in t:
            scores[mood] += 1

    mood = max(scores, key=scores.get)
    if scores[mood] == 0:
        mood = "calm"

    flags = {
        "bright": any(w in t for w in BRIGHT_WORDS),
        "dark":   any(w in t for w in DARK_WORDS),
        "soft":   any(w in t for w in SOFT_WORDS),
        "sharp":  any(w in t for w in SHARP_WORDS),
    }
    return mood, scores, flags

# ------------------------------
# HEX lighten/darken/contrast
# ------------------------------
def hex_to_rgb(h): 
    h = h.lstrip("#")
    return tuple(int(h[i:i+2],16) for i in (0,2,4))

def rgb_to_hex(rgb):
    return "#{:02x}{:02x}{:02x}".format(*[max(0,min(255,x)) for x in rgb])

def adjust_palette(hex_list: List[str], bright=False, dark=False, soft=False, sharp=False) -> List[str]:
    out = []
    for h in hex_list:
        r,g,b = hex_to_rgb(h)
        if bright: r,g,b = int(r*1.10), int(g*1.10), int(b*1.10)
        if dark:   r,g,b = int(r*0.90), int(g*0.90), int(b*0.90)
        if soft:
            mid = 128
            r = int(r*0.85 + mid*0.15)
            g = int(g*0.85 + mid*0.15)
            b = int(b*0.85 + mid*0.15)
        if sharp:
            r = int((r-128)*1.1 + 128)
            g = int((g-128)*1.1 + 128)
            b = int((b-128)*1.1 + 128)
        out.append(rgb_to_hex((r,g,b)))
    return out

# ------------------------------
# UI
# ------------------------------
st.title("🎨 AI Mood Palette Generator")
st.write("Enter any keywords or a sentence such as: **calm minimal cool-toned** / **happy sunny bright** / **dark mysterious**.")
st.write("The system will generate: a 5-color palette + mood description + usage suggestions.")

default_text = "calm minimal cool blue clean"
text = st.text_area("Input your mood/keywords here:", value=default_text, height=120)

if st.button("Generate Palette", type="primary"):
    mood, score_map, flags = analyze_text(text)
    base = BASE_PALETTES[mood]
    tuned = adjust_palette(base, **flags)

    st.subheader("Result")
    st.markdown(f"**Mood**: `{mood}` | **Modifiers detected**: {', '.join([k for k,v in flags.items() if v]) or 'None'}")
    st.write(MOOD_COPY[mood])

    st.markdown("**Palette (HEX)**")
    cols = st.columns(5)
    for i,c in enumerate(tuned):
        with cols[i]:
            st.markdown(f"""
            <div style="width:100%;height:90px;background:{c};border-radius:10px;border:1px solid rgba(0,0,0,.15)"></div>
            <div style="text-align:center;margin-top:6px;font-family:monospace">{c}</div>
            """, unsafe_allow_html=True)

    st.markdown("---")
    st.markdown("**Usage Suggestions**")
    if mood in ("calm","elegant","fresh"):
        st.write("- **Photography**: natural/soft light; **Styling**: minimal, cool tones; **UI**: white space + thin lines.")
    elif mood in ("happy","energetic"):
        st.write("- **Photography**: direct/bright light; **Styling**: high-saturation fashion; **UI**: bold buttons & fonts.")
    elif mood in ("romantic","dreamy"):
        st.write("- **Photography**: diffused soft light; **Styling**: pink/pastel fabrics; **UI**: rounded corners & soft shadows.")
    elif mood in ("dark","nostalgic","sad"):
        st.write("- **Photography**: dramatic/side lighting; **Styling**: dark tones & textures; **UI**: dark mode + gold accents.")

    st.markdown("**Copy-ready CSS Variables**")
    css_vars = ":root{\n" + "\n".join([f"  --c{i+1}: {c};" for i,c in enumerate(tuned)]) + "\n}"
    st.code(css_vars, language="css")

st.caption("Designed by Yoo Kahyung · Non-medical · For creative/educational use only.")
