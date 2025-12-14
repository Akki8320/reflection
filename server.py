from flask import Flask, request, jsonify
from flask_cors import CORS
from textblob import TextBlob
from deep_translator import GoogleTranslator
import sqlite3
from datetime import datetime

app = Flask(__name__)
CORS(app)

DB_NAME = "journal.db"

def init_db():
    conn = sqlite3.connect(DB_NAME)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS entries
                 (id INTEGER PRIMARY KEY AUTOINCREMENT,
                  text TEXT,
                  translated_text TEXT,
                  score INTEGER,
                  feedback TEXT,
                  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP)''')
    conn.commit()
    conn.close()

init_db()

@app.route('/analyze', methods=['POST'])
def analyze_sentiment():
    data = request.get_json()
    text = data.get('text', '')
    
    if not text:
        return jsonify({'error': 'No text provided'}), 400

    # Translate to English for analysis
    try:
        translated_text = GoogleTranslator(source='auto', target='en').translate(text)
    except Exception as e:
        print(f"Translation error: {e}")
        translated_text = text # Fallback to original text

    blob = TextBlob(translated_text)
    # Polarity is between -1.0 and 1.0
    polarity = blob.sentiment.polarity
    
    # Convert to 0-100 score
    # -1 -> 0, 0 -> 50, 1 -> 100
    score = int((polarity + 1) * 50)
    
    feedback = ""
    if score >= 80:
        feedback = "素晴らしい一日だったようですね！その調子でいきましょう！"
    elif score >= 60:
        feedback = "良いことがありましたね。明日も良い日になりますように。"
    elif score >= 40:
        feedback = "平穏な一日でしたか？リラックスして過ごしてください。"
    elif score >= 20:
        feedback = "少し疲れが溜まっているかもしれません。温かい飲み物でも飲んで休みましょう。"
    else:
        feedback = "辛いことがあったようですね。無理せず、自分を大切にしてください。"

    # Save to database
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("INSERT INTO entries (text, translated_text, score, feedback) VALUES (?, ?, ?, ?)",
                  (text, translated_text, score, feedback))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Database error: {e}")

    # Heuristic Emotion Calculation
    # Joy: High positive polarity
    joy = max(0, polarity) * 100
    
    # Sadness: High negative polarity (more objective/passive)
    sadness = max(0, -polarity) * (1 - subjectivity) * 100
    
    # Anger: High negative polarity + High subjectivity (active/intense)
    anger = max(0, -polarity) * subjectivity * 100
    
    # Excitement: High subjectivity (intense) + some positivity bias
    excitement = subjectivity * 100
    
    # Relief: Neutral polarity (calm)
    relief = (1 - abs(polarity)) * 100

    return jsonify({
        'score': score,
        'feedback': feedback,
        'polarity': polarity,
        'translated_text': translated_text,
        'emotions': {
            'joy': round(joy),
            'sadness': round(sadness),
            'anger': round(anger),
            'excitement': round(excitement),
            'relief': round(relief)
        }
    })

@app.route('/history/<int:id>', methods=['DELETE'])
def delete_history(id):
    try:
        conn = sqlite3.connect(DB_NAME)
        c = conn.cursor()
        c.execute("DELETE FROM entries WHERE id = ?", (id,))
        conn.commit()
        conn.close()
        return jsonify({'message': 'Deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@app.route('/history', methods=['GET'])
def get_history():
    try:
        conn = sqlite3.connect(DB_NAME)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM entries ORDER BY created_at DESC")
        rows = c.fetchall()
        conn.close()
        
        history = []
        for row in rows:
            history.append({
                'id': row['id'],
                'text': row['text'],
                'score': row['score'],
                'feedback': row['feedback'],
                'created_at': row['created_at']
            })
        return jsonify(history)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5001)
