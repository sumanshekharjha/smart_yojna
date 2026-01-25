
const userId = localStorage.getItem("user_id") || "user_" + Math.random().toString(36).substr(2, 9);
localStorage.setItem("user_id", userId);

// Get the API endpoint dynamically
const API_ENDPOINT = (() => {
  // Always use localhost:8000 for the backend API
  // The frontend can be served from anywhere, but the API is always at localhost:8000
  return "https://smartyojna.onrender.com";
})();

console.log("API Endpoint:", API_ENDPOINT);

async function sendMessage() {
  const input = document.getElementById("userInput");
  const text = input.value.trim();
  if (!text) return;

  addMessage(text, "user");
  input.value = "";

  const loadingId = "loading-" + Date.now();
  addMessage("Thinking... 🤖", "bot", loadingId);

  try {
    const response = await fetch(`${API_ENDPOINT}/chat`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        user_id: userId,
        message: text
      })
    });

    const data = await response.json();
    const loadingDiv = document.getElementById(loadingId);

    if (loadingDiv) {
      let replyText = data.reply || "⚠️ No response from server.";
      let formattedReply = replyText
        .replace(/\*\*(.*?)\*\*/g, "<b>$1</b>")
        .replace(/\n/g, "<br>");

      const verificationHtml = data.verification
        ? `<br><br><small style="color:green;font-weight:bold;">
            ${data.verification}
           </small>`
        : "";

      loadingDiv.innerHTML = formattedReply + verificationHtml;
    }

  } catch (error) {
    console.error(error);
    const loadingDiv = document.getElementById(loadingId);
    if (loadingDiv) {
      loadingDiv.innerHTML =
        "❌ <b>Connection Failed</b><br>" +
        "<small>Make sure backend is running:<br>" +
        "<b>python -m uvicorn server:app --reload</b></small>";
    }
  }
}



//  UI HELPER FUNCTIONS

function addMessage(text, type, id=null) {
    const chatBox = document.getElementById("chatBox");
    const msg = document.createElement("div");
    msg.className = type === "user" ? "user-message" : "bot-message";
    
    // Allow HTML for the bot (so we can use <b> and <br>), text for user
    if (type === "bot") {
        msg.innerHTML = text;
    } else {
        msg.innerText = text;
    }

    if(id) msg.id = id;
    
    chatBox.appendChild(msg);
    chatBox.scrollTop = chatBox.scrollHeight; // Auto scroll to bottom
}

// Allow pressing "Enter" key to send
const inputField = document.getElementById("userInput");
if (inputField) {
    inputField.addEventListener("keypress", function(e) {
        if (e.key === "Enter") sendMessage();
    });
}

function startVoiceInput() {
    const SpeechRecognition = window.SpeechRecognition || window.webkitSpeechRecognition;
    
    if (!SpeechRecognition) {
        alert("Voice input is not supported in this browser. Please use Google Chrome.");
        return;
    }

    const recognition = new SpeechRecognition();
    recognition.lang = 'hi-IN'; 
    recognition.interimResults = false;

  
    if (inputField) inputField.placeholder = "Listening... (Boliye)";

    recognition.start();

    recognition.onresult = function(event) {
        const speechResult = event.results[0][0].transcript;
        inputField.value = speechResult;
        sendMessage(); // Auto-send the message
        inputField.placeholder = "Type or speak here...";
    };

    recognition.onerror = function(event) {
        console.error("Speech Error:", event.error);
        inputField.placeholder = "Error. Try again.";
    };
}