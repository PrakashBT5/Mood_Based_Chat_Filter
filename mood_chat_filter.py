import streamlit as st
import re
from difflib import SequenceMatcher
import random

def normalize_text(text):
    """Handle common character substitutions and variations."""
    # Substitutions for Special Characters
    substitutions = {
        '@': 'a', '3': 'e', '1': 'i', '0': 'o', '5': 's',
        '$': 's', '4': 'a', '7': 't', '*': '', '#': ''
    }
    
    normalized = text.lower()
    for char, replacement in substitutions.items():
        normalized = normalized.replace(char, replacement)
    
    return normalized

def fuzzy_match(word, word_list, threshold=0.8):
    """Check if word matches any word in list with fuzzy matching."""
    normalized_word = normalize_text(word)
    
    for target_word in word_list:
        # Direct match after normalization
        if normalized_word == target_word:
            return True
        
        # Fuzzy matching for typos
        similarity = SequenceMatcher(None, normalized_word, target_word).ratio()
        if similarity >= threshold:
            return True
    
    return False

def classify_mood(message):
    """Classify message mood with typo handling and context awareness."""
    message_lower = message.lower()
    words = message.split()
    
    # Define mood keywords
    positive_words = ['happy', 'excited', 'overjoyed', 'thrilled', 'joyful', 'ecstatic', 'pleased',
    'glad', 'cheerful', 'content', 'hopeful', 'optimistic', 'confident',
    'great', 'awesome', 'excellent', 'amazing', 'wonderful', 'fantastic',
    'good', 'nice', 'brilliant', 'superb', 'magnificent', 'perfect', 'best',
    'favorite', 'outstanding', 'incredible', 'fun', 'cool', 'epic', 'sweet',
    'love', 'enjoy', 'like', 'adore', 'appreciate', 'success', 'win',
    'victory', 'inspired', 'impressed', 'kudos', 'positive', 'kind',
    'friendly', 'helpful', 'beautiful', 'pretty', 'delightful', 'pleasant']
    neutral_words = ['okay', 'fine', 'alright', 'so-so', 'meh', 'whatever', 'hmm', 'maybe',
    'nothing', 'anything', 'everything', 'normal', 'regular', 'standard',
    'average', 'usual', 'typical', 'moderate', 'routine', 'hello', 'hi',
    'bye', 'thanks', 'please', 'sure', 'welcome', 'got it', 'understood',
    'well', 'anyway', 'so', 'now', 'later', 'yesterday', 'today',
    'tomorrow', 'there', 'here', 'busy', 'ready', 'starting', 'finished',
    'almost']
    negative_words = ['sad', 'angry', 'frustrated', 'upset', 'disappointed', 'annoyed',
    'irritated', 'furious', 'hateful', 'miserable', 'depressed', 'lonely',
    'bad', 'awful', 'terrible', 'horrible', 'disgusting', 'boring',
    'useless', 'stupid', 'dumb', 'sucks', 'worst', 'fail', 'wrong',
    'messy', 'broken', 'rude', 'hostile', 'pessimistic', 'difficult',
    'hard', 'complicated', 'ugh', 'lame', 'hate']
    toxic_words = ['ass', 'bitch', 'fuck', 'shit', 'asshole', 'bastard', 'cunt', 'dick',
    'pussy', 'slut', 'damn', 'freaking', 'crap', 'retard', 'moron', 'idiot', 'nigga']
    
    # Check for toxic words with variations first (use word boundaries)
    for word in words:
        # Remove punctuation and check exact word match
        clean_word = re.sub(r'[^a-zA-Z0-9]', '', word.lower())
        if fuzzy_match(clean_word, toxic_words, threshold=0.7) and len(clean_word) >= 3:
            return 'toxic'
    
    # Simple keyword matching with basic negation handling
    positive_score = 0
    negative_score = 0
    neutral_score = 0
    
    # Check for negation words near sentiment words
    negation_words = ['not', 'no', 'never', 'nothing', 'nobody', 'nowhere', 'neither', 'nor', "don't", "won't", "can't", "isn't", "aren't"]
    has_negation = any(neg in message_lower for neg in negation_words)
    
    # Count sentiment words
    for word in words:
        word_clean = normalize_text(word)
        
        if any(pos in word_clean for pos in positive_words):
            if has_negation:
                negative_score += 1
            else:
                positive_score += 1
        elif any(neg in word_clean for neg in negative_words):
            if has_negation:
                positive_score += 1
            else:
                negative_score += 1
        elif any(neu in word_clean for neu in neutral_words):
            neutral_score += 1
    
    # Determine mood based on scores
    if positive_score > negative_score and positive_score > neutral_score:
        return 'positive'
    elif negative_score > positive_score and negative_score > neutral_score:
        return 'negative'
    elif neutral_score > 0:
        return 'neutral'
    else:
        return 'neutral'

def get_alternative_words():
    """Return alternative suggestions for toxic words."""
    return {
        'ass': 'person', 'bitch': 'person', 'fuck': 'darn', 'shit': 'stuff',
        'asshole': 'jerk', 'bastard': 'person', 'cunt': 'person', 'dick': 'jerk',
        'pussy': 'coward', 'slut': 'person', 'damn': 'darn', 'freaking': 'very',
        'crap': 'stuff', 'retard': 'person', 'moron': 'silly person', 'idiot': 'silly person'
    }

def filter_toxic_words(message):
    """Remove toxic words and their variations from the message."""
    toxic_words = ['ass', 'bitch', 'fuck', 'shit', 'asshole', 'bastard', 'cunt', 'dick',
    'pussy', 'slut', 'damn', 'freaking', 'crap', 'retard', 'moron', 'idiot']
    alternatives = get_alternative_words()
    words = message.split()
    filtered_words = []
    suggestions = []
    
    for word in words:
        clean_word = re.sub(r'[^a-zA-Z0-9]', '', word.lower())
        if fuzzy_match(clean_word, toxic_words, threshold=0.7) and len(clean_word) >= 3:
            filtered_words.append('***')
            # Find best alternative
            for toxic, alt in alternatives.items():
                if fuzzy_match(clean_word, [toxic], threshold=0.7):
                    suggestions.append(f"'{word}' → '{alt}'")
                    break
        else:
            filtered_words.append(word)
    
    return ' '.join(filtered_words), suggestions

def generate_bot_response(mood, has_toxic, suggestions):
    """Generate chatbot response based on mood analysis."""
    responses = {
        'positive': [
            "That's wonderful! 😊 Your message has such positive energy!",
            "I love the positivity in your message! ✨",
            "Great vibes! Your message brightened my day! 🌟"
        ],
        'neutral': [
            "Thanks for your message! 😐 It seems pretty balanced.",
            "Got it! Your message is clear and neutral. 👍",
            "Understood! Your message is straightforward. 📝"
        ],
        'negative': [
            "I sense some frustration in your message. 😔 Hope things get better!",
            "Your message seems a bit down. 😞 Is there anything I can help with?",
            "I understand you might be feeling upset. 💙 Take care!"
        ],
        'toxic': [
            "Whoa there! 😡 Let's keep things respectful. I've filtered your message.",
            "I detected some inappropriate language. 🚫 Let's communicate more positively!",
            "Your message contained some harsh words. 😤 I've cleaned it up for you."
        ]
    }
    
    response = random.choice(responses[mood])
    
    if has_toxic and suggestions:
        response += f"\n\n💡 **Suggestions:** {', '.join(suggestions[:3])}"
    
    return response

def get_mood_display(mood):
    """Return emoji and color for mood display."""
    mood_config = {
        'positive': ('😊', 'green'),
        'neutral': ('😐', 'blue'),
        'negative': ('😠', 'orange'),
        'toxic': ('😡', 'red')
    }
    return mood_config.get(mood, ('😐', 'blue'))

def main():
    """Main Streamlit chatbot application."""
    # Enhanced CSS for creative background and animations
    st.markdown("""
    <style>
    /* Animated background */
    .stApp {
        background: linear-gradient(-45deg, #ee7752, #e73c7e, #23a6d5, #23d5ab);
        background-size: 400% 400%;
        animation: gradientShift 15s ease infinite;
    }
    
    @keyframes gradientShift {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    /* Floating particles */
    .stApp::before {
        content: '';
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-image: 
            radial-gradient(circle at 20% 80%, rgba(120, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 80% 20%, rgba(255, 119, 198, 0.3) 0%, transparent 50%),
            radial-gradient(circle at 40% 40%, rgba(120, 219, 255, 0.3) 0%, transparent 50%);
        animation: float 20s ease-in-out infinite;
        pointer-events: none;
        z-index: -1;
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px) rotate(0deg); }
        33% { transform: translateY(-30px) rotate(120deg); }
        66% { transform: translateY(30px) rotate(240deg); }
    }
    
    /* Main container with glassmorphism */
    .main-container {
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(10px);
        border-radius: 20px;
        border: 1px solid rgba(255, 255, 255, 0.2);
        padding: 30px;
        margin: 20px;
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }
    
    /* Emoji animations */
    @keyframes bounce {
        0%, 20%, 60%, 100% { transform: translateY(0); }
        40% { transform: translateY(-15px); }
        80% { transform: translateY(-5px); }
    }
    
    @keyframes pulse {
        0% { transform: scale(1); }
        50% { transform: scale(1.2); }
        100% { transform: scale(1); }
    }
    
    .mood-emoji {
        animation: bounce 1.5s ease-in-out;
        font-size: 2.5em;
        display: inline-block;
        margin-right: 10px;
        filter: drop-shadow(0 0 10px rgba(255, 255, 255, 0.5));
    }
    
    /* Title with neon effect */
    .title-container {
        text-align: center;
        background: rgba(255, 255, 255, 0.1);
        backdrop-filter: blur(15px);
        padding: 30px;
        border-radius: 20px;
        margin-bottom: 30px;
        border: 1px solid rgba(255, 255, 255, 0.3);
        box-shadow: 0 8px 32px 0 rgba(31, 38, 135, 0.37);
    }
    
    .neon-title {
        color: #fff;
        text-shadow: 
            0 0 5px #fff,
            0 0 10px #fff,
            0 0 15px #fff,
            0 0 20px #ff00de,
            0 0 35px #ff00de,
            0 0 40px #ff00de;
        animation: flicker 2s infinite alternate;
    }
    
    @keyframes flicker {
        0%, 18%, 22%, 25%, 53%, 57%, 100% {
            text-shadow: 
                0 0 5px #fff,
                0 0 10px #fff,
                0 0 15px #fff,
                0 0 20px #ff00de,
                0 0 35px #ff00de,
                0 0 40px #ff00de;
        }
        20%, 24%, 55% {
            text-shadow: none;
        }
    }
    
    /* Enhanced buttons */
    .stButton > button {
        background: linear-gradient(45deg, #ff6b6b, #4ecdc4, #45b7d1);
        background-size: 200% 200%;
        color: white;
        border: none;
        border-radius: 25px;
        padding: 12px 25px;
        font-weight: bold;
        transition: all 0.3s ease;
        box-shadow: 0 4px 15px rgba(0, 0, 0, 0.2);
        animation: buttonGlow 3s ease infinite;
    }
    
    @keyframes buttonGlow {
        0%, 100% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
    }
    
    .stButton > button:hover {
        transform: scale(1.05) translateY(-2px);
        box-shadow: 0 8px 25px rgba(0, 0, 0, 0.3);
    }
    
    /* Chat messages with glassmorphism */
    .stChatMessage {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px) !important;
        border-radius: 15px !important;
        border: 1px solid rgba(255, 255, 255, 0.2) !important;
        margin: 10px 0 !important;
    }
    
    /* Expander styling */
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.1) !important;
        backdrop-filter: blur(10px) !important;
        border-radius: 10px !important;
    }
    </style>
    """, unsafe_allow_html=True)
    
    # Enhanced animated title with neon effect
    st.markdown("""
    <div class="title-container">
        <h1 class="neon-title" style="margin: 0; font-size: 3.5em;">🤖 Mood Filter Chatbot</h1>
        <p style="color: rgba(255, 255, 255, 0.9); margin: 15px 0 0 0; font-size: 1.3em; text-shadow: 0 0 10px rgba(255, 255, 255, 0.5);">Chat with me! I'll analyze your mood and help keep conversations positive ✨</p>
        <div style="margin-top: 15px;">
            <span style="color: rgba(255, 255, 255, 0.7); font-size: 0.9em;">🌈 Advanced AI • 🔍 Smart Filtering • ✨ Real-time Analysis</span>
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    # Initialize chat history
    if 'chat_history' not in st.session_state:
        st.session_state.chat_history = []
    
    # Chat input
    user_message = st.chat_input("Type your message here...")
    
    if user_message:
        # Add user message to history
        st.session_state.chat_history.append({"role": "user", "content": user_message})
        
        # Analyze message
        mood = classify_mood(user_message)
        emoji, color = get_mood_display(mood)
        filtered_message, suggestions = filter_toxic_words(user_message)
        has_toxic = filtered_message != user_message
        
        # Generate bot response
        bot_response = generate_bot_response(mood, has_toxic, suggestions)
        
        # Add analysis info with animated emoji
        analysis = f"**Mood:** <span class='mood-emoji'>{emoji}</span> {mood.title()}"
        if has_toxic:
            analysis += f"\n**Filtered:** {filtered_message}"
        
        # Add bot response to history
        st.session_state.chat_history.append({
            "role": "assistant", 
            "content": bot_response,
            "analysis": analysis
        })
    
    # Display chat history
    for message in st.session_state.chat_history:
        if message["role"] == "user":
            with st.chat_message("user"):
                st.write(message["content"])
        else:
            with st.chat_message("assistant"):
                st.write(message["content"])
                if "analysis" in message:
                    with st.expander("📊 Analysis Details"):
                        st.markdown(message["analysis"], unsafe_allow_html=True)
    
    # Enhanced clear chat button with spacing
    st.markdown("<br>", unsafe_allow_html=True)
    col1, col2, col3 = st.columns([1, 1, 1])
    with col2:
        if st.button("🗑️ Clear Chat", help="Clear all chat history"):
            st.session_state.chat_history = []
            st.rerun()

if __name__ == "__main__":
    main()