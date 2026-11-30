"use strict";
const token = new URLSearchParams(location.hash.slice(1)).get("token");
const requestForm = document.querySelector("#request-form");
const resetForm = document.querySelector("#reset-form");
const message = document.querySelector("#message");
if (token) {
    history.replaceState(null, "", location.pathname);
    requestForm.hidden = true;
    resetForm.hidden = false;
    document.querySelector("#heading").textContent = "Đặt lại mật khẩu";
}
async function submitRecovery(event) {
    event.preventDefault();
    const form = event.currentTarget;
    const resetting = form === resetForm;
    const password = document.querySelector("#password").value;
    if (resetting && (password !== document.querySelector("#confirm").value || !password.trim())) {
        message.textContent = "Vui lòng kiểm tra mật khẩu và nhập lại cho khớp.";
        return;
    }
    const button = form.querySelector("button");
    button.disabled = true;
    message.textContent = "Đang xử lý…";
    try {
        const response = await fetch("/account/recovery/" + (resetting ? "reset" : "request"), {
            method: "POST", headers: {"Content-Type": "application/json"},
            body: JSON.stringify(resetting ? {token, new_password: password} :
                {email: document.querySelector("#email").value.trim()})
        });
        const data = await response.json();
        message.textContent = data.message || "Không thể xử lý yêu cầu. Vui lòng thử lại.";
        if (response.ok) {
            form.reset();
            form.hidden = true;
        }
        document.querySelector("#retry").hidden = !(resetting && response.status === 400 || !resetting && response.ok);
    } catch {
        message.textContent = "Không thể kết nối. Vui lòng thử lại.";
    } finally {
        button.disabled = false;
    }
}
requestForm.addEventListener("submit", submitRecovery);
resetForm.addEventListener("submit", submitRecovery);
