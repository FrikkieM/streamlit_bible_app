import streamlit as st
import requests
import json
from collections import OrderedDict

# --- Configuration & API Constants ---

# Base URL for the parameterized API
BIBLE_API_BASE_URL = "https://bible-api.com/data/"

# Translation ID (Easily changed here for code-level switching)
TRANSLATION_ID = "web" 
TRANSLATION_NAME = "World English Bible (WEB)"

# --- IMPORTANT: NEW BOOK MAPPING ---
# Key: The short abbreviation to display on the button.
# Value: The full name (used for display title) and the API ID.
BOOK_DATA = OrderedDict([
    # Display Abbreviation : (Full Name, API ID, Testament)
    ("Gen", ("Genesis", "GEN", "OT")), ("Exo", ("Exodus", "EXO", "OT")), ("Lev", ("Leviticus", "LEV", "OT")),
    ("Num", ("Numbers", "NUM", "OT")), ("Deu", ("Deuteronomy", "DEU", "OT")), ("Jos", ("Joshua", "JOS", "OT")),
    ("Jdg", ("Judges", "JUD", "OT")), ("Rut", ("Ruth", "RUT", "OT")), ("1 Sam", ("1 Samuel", "1SA", "OT")),
    ("2 Sam", ("2 Samuel", "2SA", "OT")), ("1 Kin", ("1 Kings", "1KI", "OT")), ("2 Kin", ("2 Kings", "2KI", "OT")),
    ("1 Chr", ("1 Chronicles", "1CH", "OT")), ("2 Chr", ("2 Chronicles", "2CH", "OT")), ("Ezr", ("Ezra", "EZR", "OT")),
    ("Neh", ("Nehemiah", "NEH", "OT")), ("Est", ("Esther", "EST", "OT")), ("Job", ("Job", "JOB", "OT")),
    ("Psa", ("Psalms", "PSA", "OT")), ("Pro", ("Proverbs", "PRO", "OT")), ("Ecc", ("Ecclesiastes", "ECC", "OT")),
    ("Sol", ("Song of Solomon", "SNG", "OT")), ("Isa", ("Isaiah", "ISA", "OT")), ("Jer", ("Jeremiah", "JER", "OT")),
    ("Lam", ("Lamentations", "LAM", "OT")), ("Eze", ("Ezekiel", "EZK", "OT")), ("Dan", ("Daniel", "DAN", "OT")),
    ("Hos", ("Hosea", "HOS", "OT")), ("Joe", ("Joel", "JOL", "OT")), ("Amo", ("Amos", "AMO", "OT")),
    ("Oba", ("Obadiah", "OBA", "OT")), ("Jon", ("Jonah", "JON", "OT")), ("Mic", ("Micah", "MIC", "OT")),
    ("Nah", ("Nahum", "NAM", "OT")), ("Hab", ("Habakkuk", "HAB", "OT")), ("Zep", ("Zephaniah", "ZEP", "OT")),
    ("Hag", ("Haggai", "HAG", "OT")), ("Zec", ("Zechariah", "ZEC", "OT")), ("Mal", ("Malachi", "MAL", "OT")),
    
    ("Mat", ("Matthew", "MAT", "NT")), ("Mar", ("Mark", "MRK", "NT")), ("Luk", ("Luke", "LUK", "NT")),
    ("Joh", ("John", "JHN", "NT")), ("Act", ("Acts", "ACT", "NT")), ("Rom", ("Romans", "ROM", "NT")),
    ("1 Cor", ("1 Corinthians", "1CO", "NT")), ("2 Cor", ("2 Corinthians", "2CO", "NT")), ("Gal", ("Galatians", "GAL", "NT")),
    ("Eph", ("Ephesians", "EPH", "NT")), ("Phi", ("Philippians", "PHI", "NT")), ("Col", ("Colossians", "COL", "NT")),
    ("1 Thes", ("1 Thessalonians", "1TH", "NT")), ("2 Thes", ("2 Thessalonians", "2TH", "NT")), ("1 Tim", ("1 Timothy", "1TI", "NT")),
    ("2 Tim", ("2 Timothy", "2TI", "NT")), ("Tit", ("Titus", "TIT", "NT")), ("Phm", ("Philemon", "PHM", "NT")),
    ("Heb", ("Hebrews", "HEB", "NT")), ("Jam", ("James", "JAS", "NT")), ("1 Pet", ("1 Peter", "1PE", "NT")),
    ("2 Pet", ("2 Peter", "2PE", "NT")), ("1 Joh", ("1 John", "1JN", "NT")), ("2 Joh", ("2 John", "2JN", "NT")),
    ("3 Joh", ("3 John", "3JN", "NT")), ("Jude", ("Jude", "JUD", "NT")), ("Rev", ("Revelation", "REV", "NT"))
])

# Extract lists for Testament filtering
OT_BOOKS = [abbr for abbr, data in BOOK_DATA.items() if data[2] == 'OT']
NT_BOOKS = [abbr for abbr, data in BOOK_DATA.items() if data[2] == 'NT']
BIBLE_BOOKS = {"Old Testament (OT)": OT_BOOKS, "New Testament (NT)": NT_BOOKS}

# Chapter Counts (Remains the same, referenced by Full Name)
MAX_CHAPTERS = {
    "Genesis": 50, "Exodus": 40, "Leviticus": 27, "Numbers": 36, "Deuteronomy": 34, "Joshua": 24, "Judges": 21, "Ruth": 4, 
    "1 Samuel": 31, "2 Samuel": 24, "1 Kings": 22, "2 Kings": 25, "1 Chronicles": 29, "2 Chronicles": 36, "Ezra": 10, 
    "Nehemiah": 13, "Esther": 10, "Job": 42, "Psalms": 150, "Proverbs": 31, "Ecclesiastes": 12, "Song of Solomon": 8, 
    "Isaiah": 66, "Jeremiah": 52, "Lamentations": 5, "Ezekiel": 48, "Daniel": 12, "Hosea": 14, "Joel": 3, "Amos": 9, 
    "Obadiah": 1, "Jonah": 4, "Micah": 7, "Nahum": 3, "Habakkuk": 3, "Zephaniah": 3, "Haggai": 2, "Zechariah": 14, 
    "Malachi": 4,
    "Matthew": 28, "Mark": 16, "Luke": 24, "John": 21, "Acts": 28, "Romans": 16, "1 Corinthians": 16, "2 Corinthians": 13, 
    "Galatians": 6, "Ephesians": 6, "Philippians": 4, "Colossians": 4, "1 Thessalonians": 5, "2 Thessalonians": 3, 
    "1 Timothy": 6, "2 Timothy": 4, "Titus": 3, "Philemon": 1, "Hebrews": 13, "James": 5, "1 Peter": 5, "2 Peter": 3, 
    "1 John": 5, "2 John": 1, "3 John": 1, "Jude": 1, "Revelation": 22
}


# --- Data Fetching Function ---

@st.cache_data(ttl=3600)
def fetch_data(endpoint):
    """Generic function to fetch data from the API."""
    try:
        response = requests.get(BIBLE_API_BASE_URL + endpoint)
        response.raise_for_status()
        return response.json()
    except requests.exceptions.RequestException as e:
        st.error(f"Network Error fetching data from API. Endpoint: {endpoint}. Details: {e}")
        return None

def fetch_chapter(book_name, book_id, chapter_num):
    """Fetches an entire chapter."""
    endpoint = f"{TRANSLATION_ID}/{book_id}/{chapter_num}"
    data = fetch_data(endpoint)
    
    if data and 'verses' in data and data['verses']:
        chapter_verses = data['verses']
        ref = f"{book_name} {chapter_num}"
        translation = data.get('translation_name', TRANSLATION_NAME)
        return chapter_verses, ref, translation
    
    return [], f"{book_name} {chapter_num}", TRANSLATION_NAME

# --- Streamlit App Layout ---

st.set_page_config(
    page_title="Streamlit Bible Reader",
    layout="wide", 
    initial_sidebar_state="collapsed" 
)

st.title("📖 Streamlit Bible Reader")
st.caption(f"Translation: {TRANSLATION_NAME}")

# --- Initialize State for Navigation ---
if 'testament' not in st.session_state:
    st.session_state['testament'] = 'Old Testament (OT)'
# Use abbreviation for book tracking
if 'selected_book_abbr' not in st.session_state:
    st.session_state['selected_book_abbr'] = 'Gen' 
if 'selected_chapter' not in st.session_state:
    st.session_state['selected_chapter'] = 1


# ==========================================================
# 🗺️ TOP NAVIGATION CONTAINER 
# ==========================================================

with st.container(border=True):
    st.header("Navigate")

    # --- 1. Testament Selection Row (Two large buttons) ---
    st.markdown("#### Select Testament:")
    ot_col, nt_col = st.columns(2)
    
    testament_changed = False

    # Old Testament Button
    with ot_col:
        is_ot_selected = (st.session_state['testament'] == 'Old Testament (OT)')
        if st.button("Old Testament", key="btn_ot", use_container_width=True, type="primary" if is_ot_selected else "secondary"):
            if not is_ot_selected:
                st.session_state['testament'] = 'Old Testament (OT)'
                testament_changed = True

    # New Testament Button
    with nt_col:
        is_nt_selected = (st.session_state['testament'] == 'New Testament (NT)')
        if st.button("New Testament", key="btn_nt", use_container_width=True, type="primary" if is_nt_selected else "secondary"):
            if not is_nt_selected:
                st.session_state['testament'] = 'New Testament (NT)'
                testament_changed = True

    if testament_changed:
        current_testament = st.session_state['testament']
        # Set the first book of the new testament as selected
        st.session_state['selected_book_abbr'] = BIBLE_BOOKS[current_testament][0]
        st.session_state['selected_chapter'] = 1
        st.rerun()

    st.markdown("---")

    # --- 2. Book Selection Row (Responsive flow, using Abbreviations) ---
    st.markdown("#### Select Book:")
    book_abbr_list = BIBLE_BOOKS[st.session_state['testament']]
    
    # Use a large number of columns (e.g., 15) to allow wrapping but keep buttons tight
    cols_book = st.columns(15) 
    
    for j, abbr in enumerate(book_abbr_list):
        # We wrap through the fixed columns
        with cols_book[j % 15]:
            is_selected = (abbr == st.session_state['selected_book_abbr'])
            
            # use_container_width=False is essential to let the button size to its content (the abbreviation)
            if st.button(abbr, key=f"btn_book_{abbr}", use_container_width=False, type="primary" if is_selected else "secondary"):
                if abbr != st.session_state['selected_book_abbr']:
                    st.session_state['selected_book_abbr'] = abbr
                    st.session_state['selected_chapter'] = 1
                    st.rerun()
        
        # If the index is a multiple of 15, we start a new row of columns 
        if (j + 1) % 15 == 0 and j + 1 < len(book_abbr_list):
            cols_book = st.columns(15)
            
    st.markdown("---")
    
    # --- 3. Chapter Selection Row (Extremely Small Buttons) ---
    
    # Get the full name for display and chapter count lookup
    selected_abbr = st.session_state['selected_book_abbr']
    book_name = BOOK_DATA[selected_abbr][0]
    
    st.markdown(f"#### Select Chapter in {book_name}:")
    
    max_chapters = MAX_CHAPTERS.get(book_name, 1)
    chapter_range = range(1, max_chapters + 1)
    
    # Use 20 columns for maximum density (forcing small buttons)
    for i in range(0, max_chapters, 20):
        chapter_row = chapter_range[i:i+20]
        cols_chapter = st.columns(20) 
        
        for j, chapter in enumerate(chapter_row):
            with cols_chapter[j]:
                if j < len(chapter_row):
                    is_selected = (chapter == st.session_state['selected_chapter'])
                    
                    # use_container_width=True forces the button to fill the narrow column (2 characters wide)
                    if st.button(str(chapter), key=f"btn_chap_{chapter}", use_container_width=True, type="primary" if is_selected else "secondary"):
                        if chapter != st.session_state['selected_chapter']:
                            st.session_state['selected_chapter'] = chapter
                            st.rerun()

# ==========================================================
# 📰 READER CONTENT 
# ==========================================================

st.markdown("---")

selected_abbr = st.session_state['selected_book_abbr']
book_name = BOOK_DATA[selected_abbr][0]
book_id = BOOK_DATA[selected_abbr][1]
chapter = st.session_state['selected_chapter']

# Fetch and display the selected chapter
chapter_verses, chapter_ref, translation_name_fetched = fetch_chapter(
    book_name, book_id, chapter
)

st.subheader(f"Reading: {chapter_ref}")
st.markdown(f"*{translation_name_fetched}*")
st.markdown("---")


if chapter_verses:
    verse_content = []
    for verse in chapter_verses:
        # Format: **1** In the beginning...
        verse_content.append(f"**{verse['verse']}** {verse['text'].strip()}")
        
    st.markdown("\n\n".join(verse_content))
else:
    st.warning(f"Could not load chapter {chapter} of {book_name}. Please check your connection or chapter range.")

st.markdown("---")
st.caption(f"Data provided by Bible-API ({TRANSLATION_NAME}).")