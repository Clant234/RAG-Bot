from flask import Flask, request, jsonify, render_template_string
import os, re

app = Flask(__name__)

# Load knowledge base
def load_knowledge():
    try:
        with open("knowledge.txt", encoding="utf-8") as f:
            text = f.read()
        # Split by blank line into chunks
        chunks = [c.strip() for c in text.split("\n\n") if c.strip()]
        return chunks
    except:
        return ["Knowledge base not found."]

KNOWLEDGE = load_knowledge()

def search_knowledge(question):
    q_words = set(re.findall(r'\w+', question.lower()))
    best = None
    best_score = 0
    for chunk in KNOWLEDGE:
        c_words = set(re.findall(r'\w+', chunk.lower()))
        score = len(q_words & c_words)
        if score > best_score:
            best_score = score
            best = chunk
    if best and best_score > 0:
        return best
    return "I don't have that in my knowledge base yet. Ask me about prices, delivery, returns, opening hours, or warranty."

HTML = """
<!DOCTYPE html>
<html>
<head>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>RAG Bot - Clara's Boutique</title>
<style>
body{font-family:Arial;background:#eef2ff;margin:0;padding:20px}
.box{max-width:500px;margin:auto;background:white;padding:20px;border-radius:15px;box-shadow:0 0 10px #ddd}
h2{text-align:center;color:#4f46e5}
#chat{height:300px;overflow-y:auto;border:1px solid #ddd;padding:10px;border-radius:10px;margin-bottom:10px}
.msg{margin:8px 0;padding:10px;border-radius:10px}
.user{background:#4f46e5;color:white;text-align:right}
.bot{background:#f1f1f1}
small{color:#666}
input{width:75%;padding:10px;border-radius:10px;border:1px solid #ddd}
button{width:20%;padding:10px;border-radius:10px;background:#4f46e5;color:white;border:none}
</style>
</head>
<body>
<div class="box">
<h2>📚 RAG Bot</h2>
<p style="text-align:center">I answer from company documents <br><small>Try: returns? warranty? delivery?</small></p>
<div id="chat"><div class="msg bot">Hello! I'm a RAG Bot. I search the company's knowledge base to answer you. Ask me anything about the store!</div></div>
<input id="inp" placeholder="Ask about returns, delivery...">
<button onclick="send()">Send</button>
</div>
<script>
async function send(){
  let inp=document.getElementById('inp');
  let text=inp.value; if(!text) return;
  let chat=document.getElementById('chat');
  chat.innerHTML+='<div class="msg user">'+text+'</div>';
  inp.value='';
  let res=await fetch('/chat',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({message:text})});
  let data=await res.json();
  chat.innerHTML+='<div class="msg bot">'+data.reply+'<br><small>Source: knowledge base</small></div>';
  chat.scrollTop=chat.scrollHeight;
}
</script>
</body>
</html>
"""

@app.route("/")
def home():
    return render_template_string(HTML)

@app.route("/chat", methods=["POST"])
def chat():
    msg = request.json.get("message", "")
    reply = search_knowledge(msg)
    return jsonify({"reply": reply})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", 5000)))
