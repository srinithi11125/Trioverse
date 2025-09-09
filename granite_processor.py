# granite_processor.py
import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
import re

class GraniteProcessor:
    def __init__(self):
        self.model = None
        self.tokenizer = None
        self.model_name = "ibm-granite/granite-3.3-2b-instruct"  # Starting with 2B for easier setup
        
    def load_model(self):
        """Load the Granite model (this will take a few minutes first time)"""
        print("🤖 Loading Granite AI model...")
        print("⏳ This will take 3-5 minutes the first time (downloading model)...")
        
        try:
            self.tokenizer = AutoTokenizer.from_pretrained(self.model_name)
            self.model = AutoModelForCausalLM.from_pretrained(
                self.model_name,
                torch_dtype=torch.float16,
                device_map="auto",
                low_cpu_mem_usage=True
            )
            
            # Set to evaluation mode
            self.model.eval()
            torch.set_grad_enabled(False)
            
            print("✅ Model loaded successfully!")
            
        except Exception as e:
            print(f"❌ Error loading model: {str(e)}")
            raise e
    
    def detect_chapters(self, text):
        """Find chapter boundaries in the text"""
        if not self.model:
            self.load_model()
            
        print("🔍 Detecting chapters...")
        
        # Simple pattern matching first (fallback)
        chapter_patterns = [
            r'Chapter \d+',
            r'CHAPTER \d+',
            r'Chapter [IVXLC]+',
            r'\d+\.',
            r'Part \d+'
        ]
        
        chapters = []
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            if len(line_stripped) < 50:  # Likely a chapter title
                for pattern in chapter_patterns:
                    if re.search(pattern, line_stripped):
                        chapters.append({
                            'title': line_stripped,
                            'line_number': i,
                            'position': text.find(line)
                        })
                        break
        
        if not chapters:
            # If no chapters found, split by length
            words = text.split()
            chapter_length = len(words) // 10  # 10 chapters max
            
            for i in range(0, len(words), chapter_length):
                chapter_text = ' '.join(words[i:i+100])  # First 100 words for title
                chapters.append({
                    'title': f"Chapter {len(chapters) + 1}",
                    'line_number': -1,
                    'position': i * 5  # Approximate
                })
        
        print(f"Found {len(chapters)} chapters")
        return chapters
    
    def identify_dialogue(self, text):
        """Identify dialogue vs narration"""
        if not self.model:
            self.load_model()
            
        print("💬 Identifying dialogue...")
        
        # Simple rule-based approach (more reliable than AI for this task)
        lines = text.split('\n')
        processed_lines = []
        
        for line in lines:
            line_stripped = line.strip()
            if not line_stripped:
                processed_lines.append(line)
                continue
                
            # Check for dialogue indicators
            has_quotes = '"' in line_stripped or "'" in line_stripped
            starts_with_quote = line_stripped.startswith('"') or line_stripped.startswith("'")
            has_said = ' said ' in line_stripped.lower()
            
            if has_quotes or starts_with_quote or has_said:
                processed_lines.append(f"[DIALOGUE] {line}")
            else:
                processed_lines.append(f"[NARRATION] {line}")
        
        return '\n'.join(processed_lines)
    
    def enhance_for_speech(self, text):
        """Make text better for text-to-speech"""
        print("🎙️ Enhancing text for speech...")
        
        # Basic text cleaning for TTS
        enhanced = text
        
        # Fix common abbreviations
        replacements = {
            'Mr.': 'Mister',
            'Mrs.': 'Missus',
            'Dr.': 'Doctor',
            'Prof.': 'Professor',
            'St.': 'Saint',
            'etc.': 'etcetera',
            '&': 'and',
            '%': 'percent',
            '$': 'dollars'
        }
        
        for abbrev, full in replacements.items():
            enhanced = enhanced.replace(abbrev, full)
        
        # Add pauses after sentences
        enhanced = re.sub(r'\.(\s+)', r'.\n\n', enhanced)
        enhanced = re.sub(r'\!(\s+)', r'!\n\n', enhanced)
        enhanced = re.sub(r'\?(\s+)', r'?\n\n', enhanced)
        
        return enhanced

# Test the processor
if __name__ == "__main__":
    processor = GraniteProcessor()
    
    test_text = '''Chapter 1: The Beginning
    
    "Hello there," said John to his friend Mary.
    
    Mary looked at him with surprise. She hadn't expected to see him here.
    
    Chapter 2: The Journey
    
    The next day, they set off on their adventure.'''
    
    try:
        # Test chapter detection
        chapters = processor.detect_chapters(test_text)
        print("Chapters found:", chapters)
        
        # Test dialogue detection
        dialogue = processor.identify_dialogue(test_text)
        print("\nDialogue detection:")
        print(dialogue[:300])
        
    except Exception as e:
        print(f"Error: {e}")