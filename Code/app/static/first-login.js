"use strict";
const challenge = sessionStorage.getItem("first-login-proof");
const form = document.querySelector("#first-password");
const message = document.querySelector("#message");
const back = document.querySelector("#back");
if (sessionStorage.getItem("first-login-source") === "/dashboard") back.href = "/dashboard";
form.hidden = !challenge;
if (!challenge) message.textContent = "Hãy đăng nhập bằng mật khẩu tạm để bắt đầu.";
function finish() {
    sessionStorage.removeItem("first-login-proof");
    sessionStorage.removeItem("first-login-source");
    form.reset();
    form.hidden = true;
    back.focus();
}
back.addEventListener("click", finish);
form.addEventListener("submit", async (event) => {
    event.preventDefault();
    const password = document.querySelector("#new-password").value;
    if (!password.trim() || password !== document.querySelector("#confirm").value) {
        message.textContent = "Vui lòng kiểm tra và nhập lại mật khẩu cho khớp.";
        return;
    }
    const button = form.querySelector("button");
    button.disabled = true;
    try {
        const res = await fetch("/account/first-login", {method: "POST",
            headers: {"Content-Type": "application/json"},
            body: JSON.stringify({challenge, new_password: password})});
        const data = await res.json();
        message.textContent = data.message || "Vui lòng thử lại.";
        if (res.ok || res.status === 401) finish();
    } catch {
        message.textContent = "Không thể kết nối. Vui lòng thử lại.";
    } finally {
        button.disabled = false;
    }
});
