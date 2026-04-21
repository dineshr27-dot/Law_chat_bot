function sendMessage() {

    const input = document.getElementById("message")
    if (!input) return

    const message = input.value.trim()
    if (message === "") return

    const chat = document.getElementById("chat")
    if (!chat) return

    const userMsg = document.createElement("div")
    userMsg.className = "user-message"
    userMsg.innerText = message
    chat.appendChild(userMsg)

    input.value = ""

    const typingMsg = document.createElement("div")
    typingMsg.className = "bot-message typing"
    typingMsg.innerHTML = `
        <span></span>
        <span></span>
        <span></span>
    `
    chat.appendChild(typingMsg)
    chat.scrollTop = chat.scrollHeight

    fetch("/chat_api", {
        method: "POST",
        headers: {
            "Content-Type": "application/json"
        },
        body: JSON.stringify({
            message: message
        })
    })

    .then(res => res.json())

    .then(data => {

        typingMsg.remove()

        const botMsg = document.createElement("div")
        botMsg.className = "bot-message"

        if (data.error) {
            botMsg.innerText = data.error
        }

        else if (data.response) {
            botMsg.innerHTML = `
                <b>Bot:</b><br>
                ${data.response}
            `
        }

        else {
            botMsg.innerHTML = `
                <b>Law:</b> ${data.law || "N/A"}<br><br>
                <b>Section:</b> ${data.section || "N/A"}<br><br>
                <b>Offense:</b> ${data.offense || "N/A"}<br><br>
                <b>Punishment:</b> ${data.punishment || "N/A"}<br><br>
                <b>Fine:</b> ${data.fine || "N/A"}<br><br>
                <b>Explanation:</b> ${data.explanation || "N/A"}<br><br>
                <b>Advice:</b> ${data.advice || "N/A"}
            `
        }

        chat.appendChild(botMsg)
        chat.scrollTop = chat.scrollHeight
    })

    .catch(error => {

        console.error("Fetch Error:", error)

        typingMsg.remove()

        const botMsg = document.createElement("div")
        botMsg.className = "bot-message"
        botMsg.innerText = "Server connection failed."

        chat.appendChild(botMsg)
        chat.scrollTop = chat.scrollHeight
    })
}

function newChat() {
    const chat = document.getElementById("chat")
    if (chat) {
        chat.innerHTML = ""
    }
}

function togglePassword(inputId, icon) {

    const input = document.getElementById(inputId)
    if (!input) return

    if (input.type === "password") {
        input.type = "text"
        icon.classList.remove("fa-eye")
        icon.classList.add("fa-eye-slash")
    } else {
        input.type = "password"
        icon.classList.remove("fa-eye-slash")
        icon.classList.add("fa-eye")
    }
}