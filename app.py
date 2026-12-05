
from flask import Flask, request, jsonify, render_template_string

app = Flask(__name__)

# Load knowledge base
with open("knowledge.txt", encoding="utf-8") as f:
    docs = [line.strip() for line in f if line.strip()]

STOPWORDS = {"do","you","does","is","are","what","how","can","i","the","a","an","me","my","please","tell"}

def search(query):
    q_words = [w.strip("?.,!").lower() for w in query.lower().split()]
    q_words = [w for w in q_words if w not in STOPWORDS]
    best = None
    best_score = 0
    for doc in docs:
        doc_low = doc.lower()
        score = sum(1 for w in q_words if w in doc_low)
        if score > best_score:
            best_score = score
            best = doc
    return best, best_score

HTML = """
<!DOCTYPE html><html><head><title>RAG Bot</title>
<meta name="viewport" content="width=device-width, initial-scale=1">
<style>body{font-family:sans-serif;max-width:600px;margin:20px auto;padding:10px} 
#chat{border:1px solid #ddd;border-radius:10px;padding:10px;height:350px;overflow-y:auto}
.user{background:#2563eb;color:white;padding:8px;border-radius:10px;margin:5px;text-align:right}
.bot{background:#f1f1f1;padding:8px;border-radius:10px;margin:5px}
input{width:75%;padding:10px} button{padding:10px}</style></head>
<body><h2 style="text-align:center">📚 RAG Bot</h2>
<p style="text-align:center">I answer from company documents<br>Try: returns? warranty? delivery?</p>
<div id="chat"><div class="bot">Hello! I'm a RAG Bot. I search the company's knowledge base to answer you. Ask me anything about the store!</div></div><br>
<input id="q" placeholder="Ask about returns, delivery..."><button onclick="send()">Send</button>
<script>
async function send(){
 let q=document.getElementById('q').value; if(!q) return;
 let c=document.getElementById('chat'); c.innerHTML+=`<div class="user">${q}</div>`; document.getElementById('q').value='';
 let r=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:q})});
 let d=await r.json(); c.innerHTML+=`<div class="bot">${d.reply}</div>`; c.scrollTop=c.scrollHeight;
}
</script></body></html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json.get("message","")
    best, score = search(msg)
    if best and score >= 1:
        reply = best + "<br><small>Source: knowledge base</small>"
    else:
        reply = "I don't have that in my knowledge base yet. Please ask about returns, delivery, warranty or opening hours."
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run()
