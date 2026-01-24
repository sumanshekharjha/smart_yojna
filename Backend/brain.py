import pandas as pd
import os
import re
from textblob import TextBlob
import logging

# Set up logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class ChatBot:
    def __init__(self):
        self.user_sessions = {}
        script_dir = os.path.dirname(os.path.abspath(__file__))
        self.csv_path = os.path.join(script_dir, "schemes.csv")
        self.df = pd.DataFrame()
        
        # Hindi translations
        self.translations = {
            'hello': {
                'hi': 'नमस्ते! 👋 मैं सरकारी योजनाओं में आपकी मदद कर सकता हूं।\n\n💡 उदाहरण:\n- "महिलाओं के लिए योजना"\n- "व्यापार सहायता"\n- "छात्रों के लिए"\n- "किसानों के लिए"',
                'en': 'Hello! 👋 I can help you find government schemes.\n\n💡 Examples:\n- "schemes for women"\n- "business assistance"\n- "for students"\n- "farmer schemes"'
            },
            'found': {
                'hi': '✅ **मिली {count} योजनाएं:**\n\n',
                'en': '✅ **Found {count} matching schemes:**\n\n'
            },
            'no_found': {
                'hi': '❌ माफ़ करें, मुझे **"{keyword}"** के लिए कोई योजना नहीं मिली।\n\n💡 सुझाव:\n- अलग शब्दों का उपयोग करें\n- "महिला", "छात्र", "किसान", "व्यापार" जैसे शब्द आज़माएं',
                'en': '❌ Sorry, I couldn\'t find any schemes for **"{keyword}"**.\n\n💡 Suggestions:\n- Try different keywords\n- Use words like "women", "student", "farmer", "business"'
            },
            'no_details': {
                'hi': '🤔 कृपया अधिक विवरण दें।\n\n💡 उदाहरण:\n- "महिला उद्यमियों के लिए"\n- "छात्रों के लिए छात्रवृत्ति"\n- "किसानों के लिए ऋण"',
                'en': '🤔 Please provide more details.\n\n💡 Examples:\n- "for women entrepreneurs"\n- "scholarships for students"\n- "loans for farmers"'
            },
            'database_empty': {
                'hi': '⚠️ डेटाबेस खाली है।',
                'en': '⚠️ Database is empty.'
            },
            'error': {
                'hi': '😕 माफ़ करें, कुछ गलत हो गया। कृपया फिर से प्रयास करें।',
                'en': '😕 Sorry, something went wrong. Please try again.'
            }
        }
        
        self.load_data()

    def detect_language(self, text):
        """Detect if text is in Hindi or English"""
        try:
            # Check for Devanagari script (Hindi)
            devanagari_pattern = re.compile(r'[\u0900-\u097F]')
            if devanagari_pattern.search(text):
                return 'hi'
            
            # Default to English
            return 'en'
        except Exception as e:
            logger.error(f"Language detection error: {e}")
            return 'en'

    def get_translation(self, key, lang, **kwargs):
        """Get translated text based on language"""
        text = self.translations.get(key, {}).get(lang, self.translations.get(key, {}).get('en', ''))
        if kwargs:
            try:
                text = text.format(**kwargs)
            except KeyError as e:
                logger.error(f"Translation format error: {e}")
        return text

    def load_data(self):
        """Loads the CSV and prepares it for text search."""
        if not os.path.exists(self.csv_path):
            logger.warning(f"⚠️ schemes.csv not found at: {self.csv_path}")
            return
            
        try:
            # Read CSV with proper encoding
            self.df = pd.read_csv(self.csv_path, encoding='utf-8')
            
            if self.df.empty:
                logger.warning("⚠️ schemes.csv is empty!")
                return
            
            logger.info(f"📊 Loaded {len(self.df)} schemes")
            logger.info(f"📋 Original columns: {list(self.df.columns)}")
            
            # Standardize column names
            self.df.columns = [str(c).strip() for c in self.df.columns]
            
            # Create search text from multiple columns
            search_columns = []
            for col in ['scheme_name', 'details', 'benefits', 'eligibility', 
                       'schemeCategory', 'tags', 'level', 'slug']:
                if col in self.df.columns:
                    search_columns.append(col)
            
            if not search_columns:
                logger.error("⚠️ No searchable columns found!")
                return
            
            logger.info(f"🔍 Using columns for search: {search_columns}")
            
            # Combine all text columns
            self.df['search_text'] = ''
            for col in search_columns:
                self.df['search_text'] += ' ' + self.df[col].fillna('').astype(str)
            
            # Clean and normalize search text
            self.df['search_text'] = (
                self.df['search_text']
                .str.lower()
                .str.replace(r'[^\w\s]', ' ', regex=True)
                .str.replace(r'\s+', ' ', regex=True)
                .str.strip()
            )
            
            logger.info(f"✅ Brain Ready: {len(self.df)} schemes indexed")
            
        except Exception as e:
            logger.error(f"❌ Error loading CSV: {e}", exc_info=True)
            self.df = pd.DataFrame()

    def get_response(self, user_id, message):
        """Main response handler"""
        try:
            if not message or not message.strip():
                return "Please send a message."
            
            message_orig = message
            message_clean = message.lower().strip()
            
            # Detect language
            lang = self.detect_language(message_orig)
            
            # Initialize session
            if user_id not in self.user_sessions:
                self.user_sessions[user_id] = {"language": lang}
            else:
                self.user_sessions[user_id]["language"] = lang
            
            # Handle greetings
            greetings = ["hi", "hello", "hey", "start", "reset", 
                        "नमस्ते", "हाय", "हेलो", "शुरू", "रीसेट"]
            
            if message_clean in greetings:
                return self.get_translation('hello', lang)
            
            # Search for schemes
            return self.search_schemes(message_clean, lang)
            
        except Exception as e:
            logger.error(f"❌ Error in get_response: {e}", exc_info=True)
            return self.get_translation('error', self.user_sessions.get(user_id, {}).get('language', 'en'))

    def search_schemes(self, query, lang='en'):
        """Enhanced search with strictly prioritized keyword matching"""
        try:
            if self.df.empty:
                return self.get_translation('database_empty', lang)

            # Comprehensive stop words
            stop_words = {
                # English
                'i', 'me', 'my', 'myself', 'we', 'our', 'ours', 'ourselves',
                'you', 'your', 'yours', 'yourself', 'yourselves',
                'he', 'him', 'his', 'himself', 'she', 'her', 'hers', 'herself',
                'it', 'its', 'itself', 'they', 'them', 'their', 'theirs',
                'what', 'which', 'who', 'whom', 'this', 'that', 'these', 'those',
                'am', 'is', 'are', 'was', 'were', 'be', 'been', 'being',
                'have', 'has', 'had', 'having', 'do', 'does', 'did', 'doing',
                'a', 'an', 'the', 'and', 'but', 'if', 'or', 'because', 'as',
                'until', 'while', 'of', 'at', 'by', 'for', 'with', 'about',
                'against', 'between', 'into', 'through', 'during', 'before',
                'after', 'above', 'below', 'to', 'from', 'up', 'down', 'in',
                'out', 'on', 'off', 'over', 'under', 'again', 'further', 'then',
                'once', 'here', 'there', 'when', 'where', 'why', 'how', 'all',
                'both', 'each', 'few', 'more', 'most', 'other', 'some', 'such',
                'no', 'nor', 'not', 'only', 'own', 'same', 'so', 'than', 'too',
                'very', 's', 't', 'can', 'will', 'just', 'don', 'should', 'now',
                'scheme', 'schemes', 'yojana', 'help', 'find', 'show', 'give',
                'need', 'want', 'looking', 'search', 'tell',
                # Hindi
                'मैं', 'मुझे', 'मेरा', 'हम', 'हमारा', 'आप', 'आपका',
                'यह', 'वह', 'ये', 'वे', 'कौन', 'क्या', 'कैसे', 'कब', 'कहां',
                'है', 'हैं', 'था', 'थे', 'हो', 'होना', 'हूं',
                'का', 'की', 'के', 'में', 'से', 'को', 'ने', 'पर',
                'और', 'या', 'लेकिन', 'क्योंकि', 'जो', 'जिसे',
                'कोई', 'कुछ', 'सभी', 'बहुत', 'अधिक',
                'योजना', 'योजनाएं', 'मदद', 'खोज', 'बताओ', 'दिखाओ',
                'चाहिए', 'देख', 'ढूंढ'
            }
            
            # Extract meaningful keywords
            words = re.findall(r'\w+', query.lower())
            keywords = [w for w in words if w not in stop_words and len(w) > 1]
            
            if not keywords:
                return self.get_translation('no_details', lang)

            logger.info(f"🔍 Extracted keywords: {keywords}")

            # Enhanced scoring function with keyword counting
            def score_scheme(search_text):
                if pd.isna(search_text):
                    return 0, 0
                    
                text = str(search_text).lower()
                score = 0
                matched_count = 0
                matched_keywords = set()
                
                for keyword in keywords:
                    keyword_matched = False
                    
                    # Exact phrase match (highest priority)
                    if f' {keyword} ' in f' {text} ':
                        score += 10
                        keyword_matched = True
                    # Word boundary match
                    elif re.search(rf'\b{re.escape(keyword)}\b', text):
                        score += 8
                        keyword_matched = True
                    # Start/end match
                    elif text.startswith(keyword) or text.endswith(keyword):
                        score += 6
                        keyword_matched = True
                    # Contains keyword
                    elif keyword in text:
                        score += 4
                        keyword_matched = True
                    # Partial word match
                    else:
                        for word in text.split():
                            if keyword in word or word in keyword:
                                score += 2
                                keyword_matched = True
                                break
                    
                    if keyword_matched:
                        matched_keywords.add(keyword)
                
                return score, len(matched_keywords)

            # Apply scoring
            results = self.df['search_text'].apply(score_scheme)
            self.df['match_score'] = results.apply(lambda x: x[0])
            self.df['match_count'] = results.apply(lambda x: x[1])
            
            # Sort by Match Count (primary) then Match Score (secondary)
            # This ensures schemes matching ALL keywords appear first
            matches = self.df[self.df['match_score'] > 0].sort_values(
                by=['match_count', 'match_score'], 
                ascending=[False, False]
            ).head(10)  # Increased from 5 to 10

            if matches.empty:
                keyword_str = ', '.join(keywords[:3])
                return self.get_translation('no_found', lang, keyword=keyword_str)

            logger.info(f"✅ Found {len(matches)} matches")

            # Format response
            response = self.get_translation('found', lang, count=len(matches))
            
            for idx, row in matches.iterrows():
                # Get scheme name
                name = str(row.get('scheme_name', 'Unknown Scheme')).strip()
                
                # Get description (try multiple columns)
                desc = ''
                for col in ['benefits', 'details', 'eligibility']:
                    if col in row and pd.notna(row[col]):
                        desc = str(row[col]).strip()
                        break
                
                if not desc:
                    desc = 'No description available.'
                
                # Truncate long descriptions
                if len(desc) > 250:
                    # Try to cut at sentence
                    sentences = desc.split('.')
                    desc = sentences[0] + '.'
                    if len(desc) > 250:
                        desc = desc[:247] + "..."
                
                # Add metadata
                meta_parts = []
                if pd.notna(row.get('level')):
                    level = row['level']
                    # Try to be more specific if level is generic "State"
                    if str(level).strip().lower() == 'state' and 'rajasthan' in str(row.get('search_text', '')).lower():
                         # This is a heuristic, but helpful
                         pass 
                    meta_parts.append(f"📍 {level}")

                if pd.notna(row.get('schemeCategory')):
                    meta_parts.append(f"🏷️ {row['schemeCategory']}")
                
                # Build scheme entry
                response += f"🔹 **{name}**\n"
                if meta_parts:
                    response += f"   {' | '.join(meta_parts)}\n"
                response += f"   {desc}\n\n"
            
            # Add helpful footer
            if lang == 'hi':
                response += "\n💬 अधिक जानकारी के लिए विशिष्ट योजना के बारे में पूछें!"
            else:
                response += "\n💬 Ask about specific schemes for more details!"
            
            return response.strip()
            
        except Exception as e:
            logger.error(f"❌ Search error: {e}", exc_info=True)
            return self.get_translation('error', lang)