// filepath: c:\Users\HP\monprojet\static\js\chatbot.js
fetch('/chatbot-api/', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({message: "Bonjour, peux-tu m'aider ?"})
})
.then(r => r.json())
.then(data => alert(data.reply));