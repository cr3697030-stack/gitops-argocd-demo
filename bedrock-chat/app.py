import json
import os

import boto3
from flask import Flask, jsonify, request


app = Flask(__name__)

bedrock = boto3.client(
    "bedrock-runtime",
    region_name=os.getenv("AWS_DEFAULT_REGION", "us-east-1"),
    endpoint_url=os.getenv("AWS_ENDPOINT_URL", "http://localstack:4566"),
    aws_access_key_id=os.getenv("AWS_ACCESS_KEY_ID", "test"),
    aws_secret_access_key=os.getenv("AWS_SECRET_ACCESS_KEY", "test"),
)


@app.get("/")
def index():
    return """
<!doctype html>
<html lang="en">
  <head>
    <meta charset="utf-8">
    <meta name="viewport" content="width=device-width, initial-scale=1">
    <title>Amazon Bedrock Chat</title>
    <style>
      body { margin: 0; font-family: Arial, sans-serif; background: #0f172a; color: #e2e8f0; }
      main { max-width: 800px; margin: 40px auto; padding: 0 20px; }
      h1 { margin-bottom: 8px; }
      #mode { color: #86efac; margin-bottom: 12px; }
      #messages { height: 440px; overflow-y: auto; border: 1px solid #334155; border-radius: 10px; padding: 16px; background: #1e293b; }
      .message { margin: 12px 0; padding: 10px 12px; border-radius: 8px; white-space: pre-wrap; }
      .user { background: #0369a1; }
      .assistant { background: #334155; }
      form { display: flex; gap: 8px; margin-top: 12px; }
      input { flex: 1; padding: 12px; border: 1px solid #475569; border-radius: 8px; background: #0f172a; color: white; }
      button { padding: 12px 18px; border: 0; border-radius: 8px; background: #22c55e; color: #052e16; font-weight: bold; cursor: pointer; }
    </style>
  </head>
  <body>
    <main>
      <h1>Amazon Bedrock Chat</h1>
      <div id="mode">LocalStack demo preview</div>
      <div id="messages"></div>
      <form id="chat">
        <input id="prompt" placeholder="Ask Bedrock..." autocomplete="off" required>
        <button type="submit">Send</button>
      </form>
    </main>
    <script>
      const messages = document.getElementById("messages");
      const form = document.getElementById("chat");
      const input = document.getElementById("prompt");

      form.addEventListener("submit", async (event) => {
        event.preventDefault();
        const prompt = input.value.trim();
        if (!prompt) return;
        addMessage("You: " + prompt, "user");
        input.value = "";
        try {
          const response = await fetch("/api/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ prompt })
          });
          const data = await response.json();
          if (!response.ok) throw new Error(data.error || "Request failed");
          addMessage("Bedrock: " + data.response, "assistant");
        } catch (error) {
          addMessage("Error: " + error.message, "assistant");
        }
      });

      function addMessage(text, type) {
        const element = document.createElement("div");
        element.className = "message " + type;
        element.textContent = text;
        messages.appendChild(element);
        messages.scrollTop = messages.scrollHeight;
      }
    </script>
  </body>
</html>
"""


@app.get("/health")
def health():
    return jsonify(
        status="ok",
        mode="localstack" if os.getenv("AWS_ENDPOINT_URL") else "aws",
        model=os.getenv("BEDROCK_MODEL_ID", "amazon.titan-text-lite-v1"),
    )


@app.post("/api/chat")
def chat():
    prompt = request.get_json(silent=True)
    prompt = prompt.get("prompt", "").strip() if prompt else ""
    if not prompt:
        return jsonify(error="Prompt is required"), 400

    model_id = os.getenv("BEDROCK_MODEL_ID", "amazon.titan-text-lite-v1")
    body = json.dumps({
        "inputText": prompt,
        "textGenerationConfig": {
            "maxTokenCount": 256,
            "temperature": 0.7,
        },
    })

    try:
        result = bedrock.invoke_model(
            modelId=model_id,
            contentType="application/json",
            accept="application/json",
            body=body,
        )
        payload = json.loads(result["body"].read())
        results = payload.get("results", [])
        response = results[0].get("outputText", "") if results else payload
        return jsonify(response=response)
    except Exception as error:
        app.logger.exception("Bedrock invocation failed")
        if "not yet implemented" in str(error).lower():
            return jsonify(
                response=(
                    "LocalStack model preview\n"
                    f"Input: {prompt}\n"
                    "Status: Bedrock Runtime connected, but real model inference "
                    "is not implemented by this LocalStack edition."
                )
            )
        return jsonify(error=str(error)), 502


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080)
