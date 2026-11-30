(() => {
    "use strict";
    function hideWithin(container) {
        container.querySelectorAll(".password-visibility").forEach(field => {
            const input = field.querySelector("input");
            if (input?.type === "text") setVisible(input, field.querySelector("button"), false);
        });
    }
    function setVisible(input, button, visible) {
        const label = input.labels?.[0]?.textContent.trim() || "mật khẩu";
        input.type = visible ? "text" : "password";
        const action = visible ? "Ẩn mật khẩu" : "Hiện mật khẩu";
        button.title = action;
        button.setAttribute("aria-label", action + " – " + label);
        button.classList.toggle("is-visible", visible);
    }
    function enhance(input) {
        if (input.parentElement?.classList.contains("password-visibility")) return;
        const field = document.createElement("span");
        field.className = "password-visibility";
        const button = document.createElement("button");
        button.className = "password-visibility__toggle";
        button.type = "button";
        button.innerHTML = '<svg viewBox="0 0 24 24" width="21" height="21" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false"><path d="M2 12s3.5-7 10-7 10 7 10 7-3.5 7-10 7S2 12 2 12Z"/><circle cx="12" cy="12" r="3"/><path class="eye-slash" d="m3 3 18 18"/></svg>';
        if (input.id) button.setAttribute("aria-controls", input.id);
        input.before(field);
        field.append(input, button);
        setVisible(input, button, false);
        button.disabled = input.disabled;
        button.addEventListener("click", () => setVisible(input, button, input.type === "password"));
    }
    function scan(node) {
        if (!(node instanceof Element)) return;
        if (node.matches('input[type="password"]')) enhance(node);
        node.querySelectorAll('input[type="password"]').forEach(enhance);
    }
    scan(document.documentElement);
    new MutationObserver(records => {
        for (const record of records) {
            if (record.type === "childList") {
                record.addedNodes.forEach(scan);
            } else if (record.attributeName === "hidden" && record.target.hidden) {
                hideWithin(record.target);
            } else if (record.attributeName === "disabled") {
                const field = record.target.closest(".password-visibility");
                if (field && record.target.tagName === "INPUT") {
                    field.querySelector("button").disabled = record.target.disabled;
                }
            }
        }
    }).observe(document.body, {childList: true, subtree: true, attributes: true,
                                attributeFilter: ["hidden", "disabled"]});
    document.addEventListener("submit", event => hideWithin(event.target), true);
    document.addEventListener("reset", event => hideWithin(event.target), true);
    document.addEventListener("visibilitychange", () => {
        if (document.hidden) hideWithin(document);
    });
    window.addEventListener("pagehide", () => hideWithin(document));
})();
