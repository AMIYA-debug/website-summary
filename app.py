from flask import Flask,render_template,request,jsonify
from flask_cors import CORS
from callfns import get_web_content,make_chunk_docs,vector_db,query_output
import os
from dotenv import load_dotenv

load_dotenv()

OPENROUTER_API_KEY=os.getenv("OPENROUTER_API_KEY")
if not OPENROUTER_API_KEY:
    raise RuntimeError("OPENROUTER_API_KEY is not set")

os.environ["OPENAI_API_KEY"]=OPENROUTER_API_KEY
os.environ["OPENAI_BASE_URL"]="https://openrouter.ai/api/v1"

app=Flask(__name__)
CORS(app)

@app.route("/")
def home():
    return render_template("index.html")

@app.route("/summarize",methods=["POST"])
def summarize():
    data=request.json
    url=data.get("url")

    if not url:
        return jsonify({"error":"URL is required"}),400

    try:
        content=get_web_content(url)
        chunks=make_chunk_docs(content)
        db=vector_db(chunks)
        summary=query_output(db)
        return jsonify({"summary":summary})
    except Exception as e:
        return jsonify({"error":str(e)}),500

if __name__=="__main__":
    app.run(debug=True)
