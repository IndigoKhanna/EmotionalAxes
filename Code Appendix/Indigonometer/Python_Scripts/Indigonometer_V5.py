#Indigonometer is a tool to quickly build Hedonometer style axis of words about different emotional axes with a small team or individual
#run this in terminal to run it
#streamlit run '/Users/indigokhanna/Desktop/POCS 2/New POCS 2 assignments/Final/Indigonometer/Python_Scripts/Indigonometer_V5.py'
#Import dependencies

import pandas as pd
import streamlit as st #Needed for UI
import random #Needed for randomly selecting words
import os
import requests

@st.cache_data
#from API
#def load_words():
    #api_url = "https://hedonometer.org/api/v1/words/?format=json&wordlist__title=labMT-en-v1&limit=10222"
    #response = requests.get(api_url)
    #data = response.json()
    #word_list = [item['word'] for item in data['objects']]
    #return word_list
def load_words():
    df=pd.read_csv('/Users/indigokhanna/Desktop/POCS 2/New POCS 2 assignments/Final/Indigonometer/Data_Inputs/Hedonometer.csv')
    word_list= df['Word in English'].tolist()
    return word_list

words_list = load_words()
#possible additions: "Obvious/Subtle", "Relaxed/Tense"
AXES = ["Malicious/Kind", "Mundane/Remarkable", "Weak/Powerful", "Unpredictable/Predictable","Fragile/Immutable"]
SAVE_FILE = "/Users/indigokhanna/Desktop/POCS 2/New POCS 2 assignments/Final/Indigonometer/Data_Outputs/relative_rankings.csv"

# Colors matching st.info() (blue) and st.success() (green) boxes
WORD_A_COLOR = "#4da6ff"
WORD_B_COLOR = "#21c55d"

st.title("V3")
st.subheader("Semantic Differential Tool")

# Sidebar display options
with st.sidebar:
    st.subheader("Display Options")
    show_axis_labels = st.checkbox("Show axis labels (More/Less)", value=True)
    show_score = st.checkbox("Show numerical score", value=False)
    use_negative_label = st.checkbox("Use negative label (e.g. malicious vs kind)", value=False)

slider_fmt = None if show_score else " "

# 2. Session State for Word Selection
if 'word_a' not in st.session_state:
    st.session_state.word_a = random.choice(words_list)
    st.session_state.word_b = random.choice(words_list)

if 'words_scored' not in st.session_state:
    st.session_state.words_scored = 0

if 'slider_gen' not in st.session_state:
    st.session_state.slider_gen = 0

def refresh_words():
    st.session_state.word_a = random.choice(words_list)
    st.session_state.word_b = random.choice(words_list)
    st.session_state.slider_gen += 1

# 3. The Comparison UI
col1, col2, col3 = st.columns([2, 1, 2])
with col1:
    st.info(f"### {st.session_state.word_a}")
with col2:
    st.write("## vs")
with col3:
    st.success(f"### {st.session_state.word_b}")

st.divider()

# 4. Relative Sliders
rankings = {}
st.write("#### Move the slider toward the word that better fits the right-side attribute:")

def get_comparison_phrase(val):
    """Returns e.g. 'a little less', 'more', 'much less' based on magnitude and direction."""
    magnitude = abs(val)
    if magnitude <= 1.5:
        qualifier = "a little"
    elif magnitude <= 3.5:
        qualifier = ""
    elif magnitude < 5:
        qualifier = "much"
    else:
        qualifier = "extremely"

    direction = "less" if val < 0 else "more"
    return f"{qualifier} {direction}".strip()

for axis in AXES:
    left_attr, right_attr = axis.split('/')

    # Determine display attribute and axis end labels based on toggle
    if use_negative_label:
        display_attr = left_attr.lower()
        left_end_label = f"More {left_attr}"
        right_end_label = f"Less {left_attr}"
    else:
        display_attr = right_attr.lower()
        left_end_label = f"Less {right_attr}"
        right_end_label = f"More {right_attr}"

    # Slider with optional flanking axis labels
    if show_axis_labels:
        col_left, col_mid, col_right = st.columns([1, 5, 1])
        with col_left:
            st.markdown(
                f"<div style='text-align:right; padding-top:18px; color:#aaa; font-size:0.85em;'>{left_end_label}</div>",
                unsafe_allow_html=True
            )
        with col_mid:
            val = st.slider(f"{left_attr} / {right_attr}", -5.0, 5.0, 0.0, 0.1, key=f"{axis}_{st.session_state.slider_gen}", label_visibility="hidden", format=slider_fmt)
        with col_right:
            st.markdown(
                f"<div style='text-align:left; padding-top:18px; color:#aaa; font-size:0.85em;'>{right_end_label}</div>",
                unsafe_allow_html=True
            )
    else:
        val = st.slider(f"{left_attr} / {right_attr}", -5.0, 5.0, 0.0, 0.1, key=f"{axis}_{st.session_state.slider_gen}", label_visibility="hidden", format=slider_fmt)

    # Flip effective direction when using the negative label so the sentence reads correctly
    effective_val = -val if use_negative_label else val

    # Build single sentence with color-coded word names
    word_a = st.session_state.word_a
    word_b = st.session_state.word_b
    word_a_html = f'<span style="color:{WORD_A_COLOR}; font-weight:bold;">{word_a.capitalize()}</span>'
    word_b_html = f'<span style="color:{WORD_B_COLOR}; font-weight:bold;">{word_b.capitalize()}</span>'

    if effective_val == 0:
        sentence = f"{word_a_html} is equally {display_attr} to {word_b_html}"
    else:
        phrase = get_comparison_phrase(effective_val)
        sentence = f"{word_a_html} is {phrase} {display_attr} than {word_b_html}"

    st.markdown(
        f'<div style="background-color:var(--secondary-background-color); color:var(--text-color); padding:8px 12px; border-radius:4px; margin:4px 0 12px 0;">{sentence}</div>',
        unsafe_allow_html=True
    )
    st.markdown("<hr style='border:none; border-top:1px solid rgba(128,128,128,0.3); margin:8px 0 16px 0;'>", unsafe_allow_html=True)

    rankings[axis] = val

# 5. Button Logic
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Save Comparison & Next Pair"):
        new_data = {
            "word_a": st.session_state.word_a,
            "word_b": st.session_state.word_b,
            **rankings
        }

        df = pd.DataFrame([new_data])
        # Append to CSV
        if not os.path.isfile(SAVE_FILE):
            df.to_csv(SAVE_FILE, index=False)
        else:
            df.to_csv(SAVE_FILE, mode='a', header=False, index=False)

        st.session_state.words_scored += 2
        st.toast(f"Saved: {st.session_state.word_a} vs {st.session_state.word_b}")
        refresh_words()
        st.rerun()

with col2:
    if st.button("Skip"):
        refresh_words()
        st.rerun()

with col3:
    if st.button("Exit"):
        new_data = {
            "word_a": st.session_state.word_a,
            "word_b": st.session_state.word_b,
            **rankings
        }

        df = pd.DataFrame([new_data])
        # Append to CSV
        if not os.path.isfile(SAVE_FILE):
            df.to_csv(SAVE_FILE, index=False)
        else:
            df.to_csv(SAVE_FILE, mode='a', header=False, index=False)
        st.success("Progress saved. You can now close the application.")
        st.stop()

# 6. View Progress
if os.path.isfile(SAVE_FILE):
    with st.expander("View Saved Dataset"):
        st.dataframe(pd.read_csv(SAVE_FILE).tail(10))

st.write(f"Total words scored: {st.session_state.words_scored}")
