"use strict";

const API_PREFIX = "/api/v1";

const STORAGE_KEYS = Object.freeze({
    accessToken: "helpdesk.dashboard.accessToken",
    refreshToken: "helpdesk.dashboard.refreshToken",
    user: "helpdesk.dashboard.user",
});

const adminState = {
    user: null,
    roles: [],
    departments: [],
    page: 1,
    pageSize: 20,
    totalPages: 0,
    loading: false,
    editingUser: null,
};

const elements = {};

document.addEventListener("DOMContentLoaded", initializeAdminPage);

function initializeAdminPage() {
    cacheAdminElements();

    elements.logoutButton.addEventListener("click", handleAdminLogout);
    elements.filterForm.addEventListener("submit",handleUserFilter,);
    elements.filterReset.addEventListener("click",resetUserFilters,);
    elements.pagePrevious.addEventListener("click",showPreviousUserPage,);
    elements.pageNext.addEventListener("click",showNextUserPage,);
    elements.createToggle.addEventListener("click",toggleCreatePanel,);
    elements.createCancel.addEventListener("click",closeCreatePanel,);
    elements.createForm.addEventListener("submit",handleCreateUser,);
    elements.editDialog = document.getElementById("user-edit-dialog",);
    elements.editClose = document.getElementById("user-edit-close",);
    elements.editLoading = document.getElementById("user-edit-loading",);
    elements.editError = document.getElementById("user-edit-error",);
    elements.editForm = document.getElementById("user-edit-form",);
    elements.editTitle = document.getElementById("user-edit-title",);
    elements.editEmail = document.getElementById("user-edit-email",);
    elements.editFullName = document.getElementById("user-edit-full-name",);
    elements.editPhone = document.getElementById("user-edit-phone",);
    elements.editDepartment = document.getElementById("user-edit-department",);
    elements.editRoles = document.getElementById("user-edit-roles",);
    elements.editIsActive = document.getElementById("user-edit-is-active",);
    elements.editMeta = document.getElementById("user-edit-meta",);
    elements.editSubmit = document.getElementById("user-edit-submit",);
    elements.editNewPassword = document.getElementById("user-edit-new-password",);
    elements.editConfirmPassword = document.getElementById("user-edit-confirm-password",);
    elements.editResetPassword = document.getElementById("user-edit-reset-password",);
    elements.editResetPassword.addEventListener("click", handleResetUserPassword,);
    elements.editClose.addEventListener("click",closeUserEdit,);
    elements.editDialog.addEventListener("click",handleUserEditBackdrop,);
    elements.editForm.addEventListener("submit",handleEditUser,);

    const accessToken = sessionStorage.getItem(
        STORAGE_KEYS.accessToken,
    );
    adminState.user = readStoredUser();

    if (!accessToken || !adminState.user) {
        window.location.replace("/portal");
        return;
    }

    showSessionInformation();

    if (!hasAdminRole(adminState.user)) {
        showAccessDenied();
        return;
    }

    showAdminWorkspace();
    window.dispatchEvent(new Event("admin:authenticated"));
    startAdminWorkspace();
}

function cacheAdminElements() {
    elements.loading = document.getElementById("admin-loading");
    elements.denied = document.getElementById("admin-denied");
    elements.shell = document.getElementById("admin-shell");

    elements.sessionNavigation = document.getElementById("admin-session-navigation",);
    elements.currentUserName = document.getElementById("admin-current-user-name",);
    elements.currentUserRole = document.getElementById("admin-current-user-role",);
    elements.logoutButton = document.getElementById("admin-logout-button",);

    elements.createToggle = document.getElementById("user-create-toggle",);
    elements.createPanel = document.getElementById("user-create-panel",);
    elements.createForm = document.getElementById("user-create-form",);
    elements.createError = document.getElementById("user-create-error",);
    elements.createFullName = document.getElementById("user-create-full-name",);
    elements.createEmail = document.getElementById("user-create-email",);
    elements.createPassword = document.getElementById("user-create-password",);
    elements.createPhone = document.getElementById("user-create-phone",);
    elements.createDepartment = document.getElementById("user-create-department",);
    elements.createRoles = document.getElementById("user-create-roles",);
    elements.createIsActive = document.getElementById("user-create-is-active",);
    elements.createSubmit = document.getElementById("user-create-submit",);
    elements.createCancel = document.getElementById("user-create-cancel",);
    elements.listSummary = document.getElementById("user-list-summary",);
    elements.message = document.getElementById("admin-message");

    elements.totalUsers = document.getElementById("admin-total-users",);
    elements.activeUsers = document.getElementById("admin-active-users",);
    elements.inactiveUsers = document.getElementById("admin-inactive-users",);

    elements.filterForm = document.getElementById("user-filter-form",);
    elements.filterQuery = document.getElementById("user-filter-query",);
    elements.filterRole = document.getElementById("user-filter-role",);
    elements.filterDepartment = document.getElementById("user-filter-department",);
    elements.filterStatus = document.getElementById("user-filter-status",);
    elements.filterSubmit = document.getElementById("user-filter-submit",);
    elements.filterReset = document.getElementById("user-filter-reset",);

    elements.listLoading = document.getElementById("user-list-loading",);
    elements.listError = document.getElementById("user-list-error",);
    elements.listEmpty = document.getElementById("user-list-empty",);
    elements.tableWrapper = document.getElementById("user-table-wrapper",);
    elements.tableBody = document.getElementById("user-table-body",);

    elements.pagination = document.getElementById("user-pagination",);
    elements.pagePrevious = document.getElementById("user-page-previous",);
    elements.pageNext = document.getElementById("user-page-next",);
    elements.pageInformation = document.getElementById("user-page-information",);
    }

function readStoredUser() {
    const value = sessionStorage.getItem(STORAGE_KEYS.user);

    if (!value) return null;

    try {
        return JSON.parse(value);
    } catch (_error) {
        clearStoredSession();
        return null;
    }
}

function hasAdminRole(user) {
    return (user.roles || []).some(
        (role) => role.role_code === "ADMIN",
    );
}

function showSessionInformation() {
    elements.currentUserName.textContent =
        adminState.user.full_name || adminState.user.email;
    elements.currentUserRole.textContent = hasAdminRole(adminState.user)
        ? "Quản trị viên"
        : "Người dùng";
    elements.sessionNavigation.hidden = false;
}

function showAccessDenied() {
    elements.loading.hidden = true;
    elements.shell.hidden = true;
    elements.denied.hidden = false;
}

function showAdminWorkspace() {
    elements.loading.hidden = true;
    elements.denied.hidden = true;
    elements.shell.hidden = false;

    elements.createToggle.disabled = false;
    elements.createToggle.removeAttribute("title");
    elements.listSummary.textContent =
        "Đang chuẩn bị dữ liệu quản trị...";
}

async function startAdminWorkspace() {
    try {
        await loadAdminCatalogs();

        await Promise.all([
            loadAdminSummary(),
            loadUsers(),
        ]);
    } catch (error) {
        showListError(error.message);
    }
}

async function loadAdminCatalogs() {
    const [roles, departments] = await Promise.all([
        apiRequest("/admin/roles"),
        apiRequest("/admin/departments"),
    ]);

    adminState.roles = roles || [];
    adminState.departments = departments || [];

    populateSelect(
        elements.filterRole,
        adminState.roles,
        "role_code",
        "role_name",
        "Tất cả vai trò",
    );

    populateSelect(
        elements.filterDepartment,
        adminState.departments,
        "department_id",
        "department_name",
        "Tất cả phòng ban",
    );

    populateSelect(
        elements.createDepartment,
        adminState.departments,
        "department_id",
        "department_name",
        "Không chọn phòng ban",
    );

    renderRoleCheckboxes(elements.createRoles);
}

function populateSelect(
    select,
    items,
    valueKey,
    labelKey,
    placeholder,
) {
    select.replaceChildren();

    const defaultOption = document.createElement("option");

    defaultOption.value = "";
    defaultOption.textContent = placeholder;
    select.append(defaultOption);

    for (const item of items || []) {
        const option = document.createElement("option");

        option.value = String(item[valueKey]);
        option.textContent = item[labelKey];

        select.append(option);
    }
}

async function loadAdminSummary() {
    const [allUsers, activeUsers, inactiveUsers] =
        await Promise.all([
            apiRequest("/admin/users?page=1&page_size=1"),
            apiRequest(
                "/admin/users?page=1&page_size=1&is_active=true",
            ),
            apiRequest(
                "/admin/users?page=1&page_size=1&is_active=false",
            ),
        ]);

    elements.totalUsers.textContent = formatNumber(
        allUsers.total,
    );
    elements.activeUsers.textContent = formatNumber(
        activeUsers.total,
    );
    elements.inactiveUsers.textContent = formatNumber(
        inactiveUsers.total,
    );
}

function buildUserQuery() {
    const query = new URLSearchParams({
        page: String(adminState.page),
        page_size: String(adminState.pageSize),
    });

    const search = elements.filterQuery.value.trim();

    if (search) {
        query.set("q", search);
    }

    if (elements.filterRole.value) {
        query.set("role_code", elements.filterRole.value);
    }

    if (elements.filterDepartment.value) {
        query.set(
            "department_id",
            elements.filterDepartment.value,
        );
    }

    if (elements.filterStatus.value) {
        query.set("is_active", elements.filterStatus.value);
    }

    return query.toString();
}

async function loadUsers() {
    if (adminState.loading) return;

    setListBusy(true);
    clearListError();

    try {
        const data = await apiRequest(
            `/admin/users?${buildUserQuery()}`,
        );

        renderUserList(data);
    } catch (error) {
        showListError(error.message);
    } finally {
        setListBusy(false);
    }
}

function renderUserList(data) {
    adminState.page = data.page;
    adminState.totalPages = data.total_pages;

    elements.tableBody.replaceChildren();
    accountBulkReset();

    elements.listSummary.textContent =
        `${formatNumber(data.total)} tài khoản phù hợp`;

    const users = data.items || [];
    const hasUsers = users.length > 0;

    elements.listEmpty.hidden = hasUsers;
    elements.tableWrapper.hidden = !hasUsers;
    elements.pagination.hidden = !hasUsers;

    for (const user of users) {
        elements.tableBody.append(createUserRow(user));
    }

    const displayedTotalPages = Math.max(
        data.total_pages,
        1,
    );

    elements.pageInformation.textContent =
        `Trang ${data.page}/${displayedTotalPages}`;

    accountBulkSync();
    elements.pagePrevious.disabled = data.page <= 1;
    elements.pageNext.disabled =
        data.total_pages === 0 ||
        data.page >= data.total_pages;
}

function createUserRow(user) {
    const row = document.createElement("tr");

    row.append(
        accountBulkCell(user),
        createIdentityCell(user),
        createTextCell(
            user.department?.department_name || "Chưa phân phòng ban",
            "Phòng ban",
        ),
        createRoleCell(user.roles),
        createStatusCell(user.is_active),
        createTextCell(
            formatDateTime(user.created_at),
            "Ngày tạo",
        ),
        createActionCell(user),
    );

    return row;
}

function createIdentityCell(user) {
    const cell = document.createElement("td");
    const wrapper = document.createElement("div");
    const name = document.createElement("strong");
    const email = document.createElement("span");

    cell.dataset.label = "Tài khoản";
    wrapper.className = "admin-user-identity";

    name.textContent = user.full_name;
    email.textContent = user.email;

    wrapper.append(name, email);
    cell.append(wrapper);

    return cell;
}

function createRoleCell(roles) {
    const cell = document.createElement("td");
    const wrapper = document.createElement("div");

    cell.dataset.label = "Vai trò";
    wrapper.className = "admin-role-list";

    for (const role of roles || []) {
        const badge = document.createElement("span");

        badge.className = "admin-role-badge";
        badge.textContent = role.role_name || role.role_code;

        wrapper.append(badge);
    }

    if (!wrapper.childElementCount) {
        wrapper.textContent = "Chưa có vai trò";
    }

    cell.append(wrapper);

    return cell;
}

function createStatusCell(isActive) {
    const cell = document.createElement("td");
    const badge = document.createElement("span");

    cell.dataset.label = "Trạng thái";
    badge.className =
        "admin-account-status " +
        (
            isActive
                ? "admin-account-status--active"
                : "admin-account-status--inactive"
        );
    badge.textContent = isActive
        ? "Đang hoạt động"
        : "Đã khóa";

    cell.append(badge);

    return cell;
}

function createActionCell(user) {
    const cell = document.createElement("td");
    const button = document.createElement("button");

    cell.dataset.label = "Thao tác";

    button.type = "button";
    button.className = "admin-action-button";
    button.textContent = "Chỉnh sửa";
    button.addEventListener("click", () => {
        openUserEdit(user.user_id);
    });

    cell.append(button);

    return cell;
}

function createTextCell(value, label) {
    const cell = document.createElement("td");

    cell.dataset.label = label;
    cell.textContent = value;

    return cell;
}

async function handleUserFilter(event) {
    event.preventDefault();
    adminState.page = 1;

    await loadUsers();
}

async function resetUserFilters() {
    elements.filterQuery.value = "";
    elements.filterRole.value = "";
    elements.filterDepartment.value = "";
    elements.filterStatus.value = "";

    adminState.page = 1;

    await loadUsers();
}

async function showPreviousUserPage() {
    if (adminState.page <= 1) return;

    adminState.page -= 1;

    await loadUsers();
}

async function showNextUserPage() {
    if (adminState.page >= adminState.totalPages) return;

    adminState.page += 1;

    await loadUsers();
}

function setListBusy(busy) {
    adminState.loading = busy;
    elements.listLoading.hidden = !busy;

    for (const control of elements.filterForm.elements) {
        control.disabled = busy;
    }

    elements.pagePrevious.disabled =
        busy || adminState.page <= 1;
    elements.pageNext.disabled =
        busy ||
        adminState.totalPages === 0 ||
        adminState.page >= adminState.totalPages;
}

function showListError(message) {
    elements.listError.textContent = message;
    elements.listError.hidden = false;
    elements.listLoading.hidden = true;
}

function clearListError() {
    elements.listError.textContent = "";
    elements.listError.hidden = true;
}

function formatDateTime(value) {
    if (!value) return "—";

    const date = new Date(value);

    if (Number.isNaN(date.getTime())) return "—";

    return new Intl.DateTimeFormat("vi-VN", {
        day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    }).format(date);
}

function formatNumber(value) {
    return new Intl.NumberFormat("vi-VN").format(
        Number(value || 0),
    );
}

function renderRoleCheckboxes(container, selectedIds = new Set()) {
    container.replaceChildren();

    for (const role of adminState.roles) {
        if (!role.is_active) continue;

        const label = document.createElement("label");
        const input = document.createElement("input");
        const text = document.createElement("span");

        label.className = "role-checkbox";

        input.type = "checkbox";
        input.name = "user-role";
        input.value = String(role.role_id);
        input.checked = selectedIds.has(role.role_id);

        text.textContent = role.role_name;

        label.append(input, text);
        container.append(label);
    }
}

function selectedRoleIds(container) {
    return Array.from(
        container.querySelectorAll(
            'input[name="user-role"]:checked',
        ),
        (input) => Number(input.value),
    );
}

function toggleCreatePanel() {
    const shouldOpen = elements.createPanel.hidden;

    elements.createPanel.hidden = !shouldOpen;
    elements.createToggle.setAttribute(
        "aria-expanded",
        String(shouldOpen),
    );
    elements.createToggle.textContent = shouldOpen
        ? "Đóng biểu mẫu"
        : "Thêm tài khoản";

    if (shouldOpen) {
        window.setTimeout(
            () => elements.createFullName.focus(),
            0,
        );
    }
}

function closeCreatePanel() {
    elements.createPanel.hidden = true;
    elements.createToggle.setAttribute(
        "aria-expanded",
        "false",
    );
    elements.createToggle.textContent = "Thêm tài khoản";

    elements.createForm.reset();
    elements.createIsActive.checked = true;

    clearCreateError();

    populateSelect(
        elements.createDepartment,
        adminState.departments,
        "department_id",
        "department_name",
        "Không chọn phòng ban",
    );

    renderRoleCheckboxes(elements.createRoles);
}

async function handleCreateUser(event) {
    event.preventDefault();
    clearCreateError();

    const roleIds = selectedRoleIds(elements.createRoles);

    if (!roleIds.length) {
        showCreateError("Vui lòng chọn ít nhất một vai trò.");
        return;
    }

    const departmentValue = elements.createDepartment.value;
    const phone = elements.createPhone.value.trim();

    setCreateBusy(true);

    try {
        const user = await apiRequest("/admin/users", {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                email: elements.createEmail.value.trim(),
                full_name: elements.createFullName.value.trim(),
                password: elements.createPassword.value,
                phone: phone || null,
                department_id: departmentValue
                    ? Number(departmentValue)
                    : null,
                role_ids: roleIds,
                is_active: elements.createIsActive.checked,
            }),
        });

        elements.message.textContent =
            `Đã tạo tài khoản ${user.email} thành công.`;
        elements.message.hidden = false;

        closeCreatePanel();

        adminState.page = 1;

        await Promise.all([
            loadAdminSummary(),
            loadUsers(),
        ]);
    } catch (error) {
        showCreateError(error.message);
    } finally {
        setCreateBusy(false);
    }
}

function setCreateBusy(busy) {
    for (const control of elements.createForm.elements) {
        control.disabled = busy;
    }

    elements.createToggle.disabled = busy;
    elements.createSubmit.textContent = busy
        ? "Đang tạo..."
        : "Tạo tài khoản";
}

function showCreateError(message) {
    elements.createError.textContent = message;
    elements.createError.hidden = false;
}

function clearCreateError() {
    elements.createError.textContent = "";
    elements.createError.hidden = true;
}

function resetUserEditDialog() {
    adminState.editingUser = null;

    elements.editLoading.hidden = false;
    clearEditError();
    elements.editForm.hidden = true;
    elements.editForm.reset();
}

async function openUserEdit(userId) {
    resetUserEditDialog();

    if (!elements.editDialog.open) {
        elements.editDialog.showModal();
    }

    try {
        const user = await apiRequest(
            `/admin/users/${userId}`,
        );

        adminState.editingUser = user;
        renderUserEdit(user);
    } catch (error) {
        elements.editLoading.hidden = true;
        showEditError(error.message);
    }
}

function renderUserEdit(user) {
    elements.editTitle.textContent = user.full_name;
    elements.editEmail.value = user.email;
    elements.editFullName.value = user.full_name;
    elements.editPhone.value = user.phone || "";

    populateSelect(
        elements.editDepartment,
        adminState.departments,
        "department_id",
        "department_name",
        "Không chọn phòng ban",
    );

    elements.editDepartment.value = user.department
        ? String(user.department.department_id)
        : "";

    renderRoleCheckboxes(
        elements.editRoles,
        new Set(
            (user.roles || []).map((role) => role.role_id),
        ),
    );

    elements.editIsActive.checked = user.is_active;
    elements.editMeta.textContent =
        `Tạo lúc ${formatDateTime(user.created_at)} · ` +
        `Cập nhật lúc ${formatDateTime(user.updated_at)}`;

    elements.editLoading.hidden = true;
    elements.editError.hidden = true;
    elements.editForm.hidden = false;

    elements.editNewPassword.value = "";
    elements.editConfirmPassword.value = "";
    elements.editResetPassword.disabled = false;
    elements.editResetPassword.textContent = "Đặt lại mật khẩu";


    protectCurrentAdminAccount();
}

function protectCurrentAdminAccount() {
    const editingUser = adminState.editingUser;
    const currentUserId = adminState.user?.user_id;

    if (!editingUser || editingUser.user_id !== currentUserId) {
        return;
    }

    elements.editIsActive.disabled = true;

    const adminRole = adminState.roles.find(
        (role) => role.role_code === "ADMIN",
    );

    if (!adminRole) return;

    const adminRoleInput = elements.editRoles.querySelector(
        `input[value="${adminRole.role_id}"]`,
    );

    if (adminRoleInput) {
        adminRoleInput.checked = true;
        adminRoleInput.disabled = true;
    }
}

function closeUserEdit() {
    if (elements.editDialog.open) {
        elements.editDialog.close();
    }

    adminState.editingUser = null;
}

function handleUserEditBackdrop(event) {
    if (event.target === elements.editDialog) {
        closeUserEdit();
    }
}

async function handleEditUser(event) {
    event.preventDefault();
    clearEditError();

    const user = adminState.editingUser;

    if (!user) {
        showEditError("Không xác định được tài khoản.");
        return;
    }

    const roleIds = selectedRoleIds(elements.editRoles);

    if (!roleIds.length) {
        showEditError("Tài khoản phải có ít nhất một vai trò.");
        return;
    }

    const phone = elements.editPhone.value.trim();
    const departmentValue = elements.editDepartment.value;

    setEditBusy(true);

    try {
        await apiRequest(`/admin/users/${user.user_id}`, {
            method: "PATCH",
            headers: {
                "Content-Type": "application/json",
            },
            body: JSON.stringify({
                full_name: elements.editFullName.value.trim(),
                phone: phone || null,
                department_id: departmentValue
                    ? Number(departmentValue)
                    : null,
                is_active: elements.editIsActive.checked,
            }),
        });

        await synchronizeUserRoles(
            user.user_id,
            user.roles || [],
            roleIds,
        );

        const updatedUser = await apiRequest(
            `/admin/users/${user.user_id}`,
        );

        updateCurrentAdminSession(updatedUser);

        elements.message.textContent =
            `Đã cập nhật tài khoản ${updatedUser.email}.`;
        elements.message.hidden = false;

        closeUserEdit();

        await Promise.all([
            loadAdminSummary(),
            loadUsers(),
        ]);
    } catch (error) {
        showEditError(error.message);
    } finally {
        setEditBusy(false);
    }
}    

function setResetPasswordBusy(busy) {
    elements.editNewPassword.disabled = busy;
    elements.editConfirmPassword.disabled = busy;
    elements.editResetPassword.disabled = busy;
    elements.editResetPassword.textContent = busy
        ? "Đang xử lý..."
        : "Đặt lại mật khẩu";
}

async function handleResetUserPassword() {
    clearEditError();
    const user = adminState.editingUser;

    if (!user) {
        showEditError("Không tìm thấy tài khoản cần đặt lại mật khẩu.");
        return;
    }

    const password = elements.editNewPassword.value;
    const confirmation = elements.editConfirmPassword.value;

    if (!password.trim()) {
        showEditError("Vui lòng nhập mật khẩu mới.");
        return;
    }

    if (password.length < 8 || password.length > 128) {
        showEditError("Mật khẩu phải có từ 8 đến 128 ký tự.");
        return;
    }

    if (password !== confirmation) {
        showEditError("Mật khẩu xác nhận không khớp.");
        return;
    }

    const confirmed = window.confirm(
        `Bạn có chắc muốn đặt lại mật khẩu cho tài khoản ${user.email}?`
    );

    if (!confirmed) {
        return;
    }

    setResetPasswordBusy(true);

    try {
        await apiRequest(
            `/admin/users/${user.user_id}/reset-password`,
            {
                method: "POST",
                headers: {
                    "Content-Type": "application/json",
                },
                body: JSON.stringify({
                    new_password: password,
                }),
            }
        );

        elements.editNewPassword.value = "";
        elements.editConfirmPassword.value = "";

        if (user.user_id === adminState.user?.user_id) {
            clearStoredSession();
            window.location.replace("/portal");
            return;
        }

        elements.editError.classList.remove("alert--error");
        elements.editError.classList.add("alert--success");
        elements.editError.textContent =
            "Đặt lại mật khẩu thành công. Tài khoản cần đăng nhập lại.";
        elements.editError.hidden = false;
    } catch (error) {
        showEditError(error.message);
    } finally {
        setResetPasswordBusy(false);
    }
}


// ROLE_SYNC_FIX_V1
async function synchronizeUserRoles(userId, existingRoles, selectedIds) {
    const path = `/admin/users/${userId}`;
    const current = await apiRequest(path);
    const existingIds = new Set((current.roles || []).map(role => Number(role.role_id)));
    const desired = new Set(selectedIds.map(Number));
    for (const roleId of desired) {
        if (existingIds.has(roleId)) continue;
        try {
            await apiRequest(`${path}/roles/${roleId}`, {method: "PUT"});
        } catch (error) {
            if (error.code !== "ROLE_ALREADY_ASSIGNED") throw error;
            const latest = await apiRequest(path);
            if (!(latest.roles || []).some(r => Number(r.role_id) === roleId)) throw error;
        }
    }
    for (const roleId of existingIds) {
        if (desired.has(roleId)) continue;
        try {
            await apiRequest(`${path}/roles/${roleId}`, {method: "DELETE"});
        } catch (error) {
            if (error.code !== "ROLE_ASSIGNMENT_NOT_FOUND") throw error;
            const latest = await apiRequest(path);
            if ((latest.roles || []).some(r => Number(r.role_id) === roleId)) throw error;
        }
    }
    const latest = await apiRequest(path);
    const actual = new Set((latest.roles || []).map(r => Number(r.role_id)));
    if (actual.size !== desired.size || [...desired].some(id => !actual.has(id))) {
        throw new Error("Vai trò chưa khớp với lựa chọn. Vui lòng kiểm tra và lưu lại.");
    }
}

function updateCurrentAdminSession(updatedUser) {
    if (
        updatedUser.user_id !== adminState.user?.user_id
    ) {
        return;
    }

    adminState.user = {
        ...adminState.user,
        full_name: updatedUser.full_name,
        phone: updatedUser.phone,
        department: updatedUser.department,
        roles: updatedUser.roles,
        is_active: updatedUser.is_active,
    };

    sessionStorage.setItem(
        STORAGE_KEYS.user,
        JSON.stringify(adminState.user),
    );

    showSessionInformation();
}

function setEditBusy(busy) {
    for (const control of elements.editForm.elements) {
        control.disabled = busy;
    }

    elements.editClose.disabled = busy;
    elements.editSubmit.textContent = busy
        ? "Đang lưu..."
        : "Lưu thay đổi";

    if (!busy) {
        protectCurrentAdminAccount();
    }
}

function showEditError(message) {
    if (!String(message ?? "").trim()) {
        clearEditError();
        return;
    }
    elements.editError.classList.remove("alert--success");
    elements.editError.classList.add("alert--error");
    elements.editError.textContent = message;
    elements.editError.hidden = false;
    elements.editLoading.hidden = true;
}

function clearEditError() {
    elements.editError.classList.remove("alert--success");
    elements.editError.classList.add("alert--error");
    elements.editError.textContent = "";
    elements.editError.hidden = true;
}

async function handleAdminLogout() {
    const accessToken = sessionStorage.getItem(
        STORAGE_KEYS.accessToken,
    );
    const refreshToken = sessionStorage.getItem(
        STORAGE_KEYS.refreshToken,
    );

    try {
        if (accessToken && refreshToken) {
            await fetch(`${API_PREFIX}/auth/logout`, {
                method: "POST",
                headers: {
                    "Authorization": `Bearer ${accessToken}`,
                    "Content-Type": "application/json",
                    "Accept": "application/json",
                },
                body: JSON.stringify({
                    refresh_token: refreshToken,
                }),
            });
        }
    } finally {
        clearStoredSession();
        window.location.replace("/portal");
    }
}

function clearStoredSession() {
    for (const key of Object.values(STORAGE_KEYS)) {
        sessionStorage.removeItem(key);
    }
}
async function apiRequest(path, options = {}, retry = true) {
    const headers = new Headers(options.headers || {});
    const accessToken = sessionStorage.getItem(
        STORAGE_KEYS.accessToken,
    );

    headers.set("Accept", "application/json");

    if (accessToken) {
        headers.set("Authorization", `Bearer ${accessToken}`);
    }

    let response;

    try {
        response = await fetch(`${API_PREFIX}${path}`, {
            ...options,
            headers,
        });
    } catch (_error) {
        throw new Error("Không thể kết nối đến máy chủ.");
    }

    if (response.status === 401 && retry) {
        const refreshed = await refreshAdminSession();

        if (refreshed) {
            return apiRequest(path, options, false);
        }
    }

    const payload = await parseResponse(response);

    if (!response.ok) {
        if (response.status === 401) {
            clearStoredSession();
            window.location.replace("/portal");
        }

        const requestError = new Error(
            errorMessage(
                payload,
                `Yêu cầu thất bại (${response.status}).`,
            ),
        );

        requestError.status = response.status;
        requestError.code = payload?.code || null;

        throw requestError;
    }

    return payload?.data;
}

async function refreshAdminSession() {
    const refreshToken = sessionStorage.getItem(
        STORAGE_KEYS.refreshToken,
    );

    if (!refreshToken) return false;

    try {
        const response = await fetch(`${API_PREFIX}/auth/refresh`, {
            method: "POST",
            headers: {
                "Content-Type": "application/json",
                "Accept": "application/json",
            },
            body: JSON.stringify({
                refresh_token: refreshToken,
            }),
        });

        const payload = await parseResponse(response);

        if (!response.ok || !payload?.data?.access_token) {
            clearStoredSession();
            return false;
        }

        sessionStorage.setItem(
            STORAGE_KEYS.accessToken,
            payload.data.access_token,
        );

        if (payload.data.refresh_token) {
            sessionStorage.setItem(
                STORAGE_KEYS.refreshToken,
                payload.data.refresh_token,
            );
        }

        if (payload.data.user) {
            adminState.user = payload.data.user;
            sessionStorage.setItem(
                STORAGE_KEYS.user,
                JSON.stringify(payload.data.user),
            );
            showSessionInformation();
        }

        return true;
    } catch (_error) {
        clearStoredSession();
        return false;
    }
}

async function parseResponse(response) {
    if (response.status === 204) return null;

    const contentType = response.headers.get("content-type") || "";

    if (!contentType.includes("application/json")) return null;

    try {
        return await response.json();
    } catch (_error) {
        return null;
    }
}

function errorMessage(payload, fallback) {
    if (payload?.message && payload?.errors?.[0]?.message) {
        const field = payload.errors[0].field
            ? `${payload.errors[0].field}: `
            : "";

        return `${payload.message} ${field}${payload.errors[0].message}`;
    }

    if (payload?.message) return payload.message;
    if (typeof payload?.detail === "string") return payload.detail;

    return fallback;
}


// Bulk user import
 function initializeBulkUserImport() {
    const get = id => document.getElementById("user-import-" + id);
    const dialog = get("dialog"), file = get("file"), message = get("message");
    const results = get("results"), preview = get("preview"), confirm = get("confirm"), close = get("close");
    if (!dialog) return;
    let ready = false, busy = false;
    function reset() {
        ready = false; confirm.disabled = true;
        results.replaceChildren(); message.textContent = "";
    }
    get("toggle").addEventListener("click", () => { file.value = ""; reset(); dialog.showModal(); });
    close.addEventListener("click", () => { if (!busy) dialog.close(); });
    dialog.addEventListener("cancel", e => { if (busy) e.preventDefault(); });
    dialog.addEventListener("close", () => { file.value = ""; reset(); });
    file.addEventListener("change", reset);
    get("template").addEventListener("click", async () => {
        const button = get("template"); button.disabled = true;
        try {
            const download = () => fetch(`${API_PREFIX}/admin/users/import/template`, {
                headers: {Authorization: `Bearer ${sessionStorage.getItem(STORAGE_KEYS.accessToken) || ""}`}
            });
            let response = await download();
            if (response.status === 401 && await refreshAdminSession()) response = await download();
            if (!response.ok) throw new Error(`Không tải được file mẫu (${response.status}).`);
            const url = URL.createObjectURL(await response.blob());
            const a = document.createElement("a"); a.href = url; a.download = "Mau_nhap_tai_khoan.xlsx";
            document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
        } catch (e) { alert(e.message); } finally { button.disabled = false; }
    });
    async function submit(isPreview) {
        if (busy || (!isPreview && !ready)) return;
        const selected = file.files[0];
        if (!selected || !selected.name.toLowerCase().endsWith(".xlsx") || selected.size > 2 * 1024 * 1024) {
            reset(); message.textContent = "Chọn file .xlsx không quá 2 MB."; return;
        }
        reset(); busy = true;
        preview.disabled = file.disabled = close.disabled = true;
        message.textContent = isPreview ? "Đang kiểm tra..." : "Đang nhập tài khoản...";
        try {
            const body = new FormData(); body.append("file", selected);
            const data = await apiRequest(`/admin/users/import?preview=${isPreview}`, {method:"POST", body});
            for (const item of data.results) {
                const tr = document.createElement("tr");
                [item.row, item.full_name, item.email, item.valid ? (isPreview ? "Hợp lệ" : "Thành công") : item.error].forEach((value, i) => {
                    const td = document.createElement("td"); td.textContent = value ?? "";
                    if (i === 3) td.style.color = item.valid ? "#15803d" : "#dc2626";
                    tr.append(td);
                }); results.append(tr);
            }
            message.textContent = `Tổng: ${data.total} | ${isPreview ? "Hợp lệ" : "Thành công"}: ${data.success} | Lỗi: ${data.failed}`;
            ready = isPreview && data.success > 0;
            if (!isPreview) {
                adminState.page = 1;
                try { await Promise.all([loadUsers(), loadAdminSummary()]); }
                catch { message.textContent += " | Tải lại trang để cập nhật danh sách."; }
            }
        } catch (e) { message.textContent = e.message; }
        finally { busy = false; preview.disabled = file.disabled = close.disabled = false; confirm.disabled = !ready; }
    }
    preview.addEventListener("click", () => submit(true));
    confirm.addEventListener("click", () => { if (ready && window.confirm("Tạo các tài khoản hợp lệ?")) submit(false); });
}
if (document.readyState === "loading") {
    document.addEventListener("DOMContentLoaded", initializeBulkUserImport, {once:true});
} else {
    initializeBulkUserImport();
}

// ACCOUNT_EXPORT_V1
let accountBulkBusy = false;
const accountBulkSelected = new Map();
const accountBulkGet = id => document.getElementById(id);
function accountBulkReset() { accountBulkSelected.clear(); }
function accountBulkSync() {
    const boxes = [...document.querySelectorAll("#user-table-body .account-bulk-check:not([data-protected])")];
    for (const box of boxes) box.disabled = accountBulkBusy;
    const all = accountBulkGet("account-bulk-all");
    all.checked = boxes.length > 0 && boxes.every(b => b.checked);
    all.indeterminate = boxes.some(b => b.checked) && !all.checked;
    all.disabled = accountBulkBusy || !boxes.length;
    accountBulkGet("account-bulk-count").textContent = `Đã chọn ${accountBulkSelected.size} tài khoản`;
    accountBulkGet("account-bulk-lock").disabled = accountBulkBusy || ![...accountBulkSelected.values()].some(u => u.is_active);
    accountBulkGet("account-bulk-unlock").disabled = accountBulkBusy || ![...accountBulkSelected.values()].some(u => !u.is_active);
}
function accountBulkCell(user) {
    const cell = document.createElement("td"); cell.dataset.label = "Chọn";
    const box = document.createElement("input"); box.type = "checkbox"; box.className = "account-bulk-check";
    box.setAttribute("aria-label", `Chọn ${user.email}`);
    if (hasAdminRole(user) || user.user_id === adminState.user?.user_id) {
        box.disabled = true; box.dataset.protected = "1"; box.title = "Tài khoản quản trị được bảo vệ";
    }
    box.addEventListener("change", () => {
        if (box.checked) accountBulkSelected.set(user.user_id, user); else accountBulkSelected.delete(user.user_id);
        accountBulkSync();
    });
    cell.append(box); return cell;
}
async function accountBulkApply(active) {
    if (accountBulkBusy || adminState.loading) return;
    const users = [...accountBulkSelected.values()].filter(u => u.is_active !== active);
    if (!users.length || !window.confirm(`${active ? "Mở khóa" : "Khóa"} ${users.length} tài khoản?`)) return;
    accountBulkBusy = true; accountBulkSync();
    const result = accountBulkGet("account-bulk-result");
    let ok = 0; const errors = [];
    try {
        for (const user of users) {
            result.textContent = `Đang xử lý ${ok + errors.length}/${users.length}...`;
            try {
                const latest = await apiRequest(`/admin/users/${user.user_id}`);
                if (hasAdminRole(latest) || latest.user_id === adminState.user?.user_id) throw new Error("Tài khoản quản trị được bảo vệ.");
                await apiRequest(`/admin/users/${user.user_id}`, {method:"PATCH", headers:{"Content-Type":"application/json"}, body:JSON.stringify({is_active:active})});
                ok++;
            } catch(e) { errors.push(`${user.email}: ${e.message}`); }
        }
        await Promise.all([loadUsers(), loadAdminSummary()]);
    } finally {
        accountBulkBusy = false; accountBulkSync();
        result.textContent = `Thành công: ${ok} | Lỗi: ${errors.length}` + (errors.length ? "\n" + errors.join("\n") : "");
    }
}
document.addEventListener("DOMContentLoaded", () => {
    const all = accountBulkGet("account-bulk-all");
    all.addEventListener("change", () => {
        const checked = all.checked;
        for (const box of document.querySelectorAll("#user-table-body .account-bulk-check:not(:disabled)")) {
            box.checked = checked; box.dispatchEvent(new Event("change"));
        }
    });
    accountBulkGet("account-bulk-lock").addEventListener("click", () => accountBulkApply(false));
    accountBulkGet("account-bulk-unlock").addEventListener("click", () => accountBulkApply(true));
    const button = accountBulkGet("user-export");
    button.addEventListener("click", async () => {
        button.disabled = true;
        try {
            const query = new URLSearchParams(buildUserQuery()); query.delete("page"); query.delete("page_size");
            const download = () => fetch(`${API_PREFIX}/admin/users/export?${query}`, {headers:{Authorization:`Bearer ${sessionStorage.getItem(STORAGE_KEYS.accessToken) || ""}`}});
            let response = await download();
            if (response.status === 401 && await refreshAdminSession()) response = await download();
            if (!response.ok) throw new Error(`Không xuất được Excel (${response.status}). Hãy kiểm tra quyền hoặc thu hẹp bộ lọc.`);
            const url = URL.createObjectURL(await response.blob());
            const a = document.createElement("a"); a.href = url; a.download = "Danh_sach_tai_khoan.xlsx";
            document.body.append(a); a.click(); a.remove(); setTimeout(() => URL.revokeObjectURL(url), 1000);
        } catch(e) { alert(e.message); } finally { button.disabled = false; }
    });
});


// DEPARTMENT_MANAGEMENT_V1
 document.addEventListener('DOMContentLoaded', () => {
 const el = id => document.getElementById(id);
 let rows=[], editing=null;
 const message = text => {el('dept-message').textContent=text;};
 function render(){
 const body=el('dept-rows'); body.replaceChildren();
 const q=el('dept-search').value.toLocaleLowerCase().trim();
 const summary=el('dept-summary'); summary.replaceChildren();
 for(const [label,value] of [['Tổng phòng ban',rows.length],['Đang hoạt động',rows.filter(d=>d.is_active).length],['Ngừng hoạt động',rows.filter(d=>!d.is_active).length]]){const card=document.createElement('div');card.className='admin-summary-card';const title=document.createElement('span');title.textContent=label;const number=document.createElement('strong');number.textContent=value;card.append(title,number);summary.append(card);}
 const filtered=rows.filter(d=>d.department_name.toLocaleLowerCase().includes(q));
 for(const d of filtered){
 const tr=body.insertRow(); for(const [label,v] of [['ID',d.department_id],['Tên phòng ban',d.department_name],['Nhân sự',d.user_count]]){const td=tr.insertCell();td.dataset.label=label;td.textContent=v;}
 const td=tr.insertCell();td.dataset.label='Trạng thái';const status=document.createElement('span');status.className='catalog-status catalog-status--'+(d.is_active?'active':'inactive');status.textContent=d.is_active?'Hoạt động':'Ngừng hoạt động';td.append(status);
 const b=document.createElement('button'); b.type='button'; b.className='button button--secondary'; b.textContent='Chỉnh sửa'; b.onclick=()=>open(d); const action=tr.insertCell();action.dataset.label='Thao tác';action.append(b);
 } if(!filtered.length){const td=body.insertRow().insertCell();td.colSpan=5;td.textContent='Không tìm thấy phòng ban.';} }
 function open(d){editing=d?.department_id??null; el('dept-name').value=d?.department_name??''; el('dept-description').value=d?.description??''; el('dept-active').value=String(d?.is_active??true); el('dept-form').hidden=false; el('dept-name').focus();}
 async function refresh(){try{rows=await apiRequest('/admin/departments/management');render();message('');}catch(e){console.error('Department list:',e);message(e.message+' (HTTP '+(e.status||'—')+')');throw e;}}
 el('dept-add').onclick=()=>open(null); el('dept-cancel').onclick=()=>{el('dept-form').hidden=true;}; el('dept-search').oninput=render;
 el('dept-form').onsubmit=async e=>{e.preventDefault();const b=e.target.querySelector('[type=submit]');b.disabled=true;try{
 await apiRequest('/admin/departments'+(editing===null?'':'/'+editing),{method:editing===null?'POST':'PATCH',headers:{'Content-Type':'application/json'},body:JSON.stringify({department_name:el('dept-name').value,description:el('dept-description').value,is_active:el('dept-active').value==='true'})});
 el('dept-form').hidden=true;message('Đã lưu phòng ban.');await refresh();await loadAdminCatalogs();await loadUsers();
 }catch(err){message(err.message);}finally{b.disabled=false;}};
 const shell=el('admin-shell'); if(!shell.hidden)refresh().catch(e=>message(e.message));else {const observer=new MutationObserver(()=>{if(!shell.hidden){observer.disconnect();refresh().catch(e=>message(e.message));}});observer.observe(shell,{attributes:true,attributeFilter:['hidden']});}
 });

document.addEventListener("DOMContentLoaded", async () => {
 const form=document.getElementById("operating-form"); if(!form)return;
 const fields=document.getElementById("operating-fields"), msg=document.getElementById("operating-message");
 const keys=["auto_assign","assignment_notice","sla_notice","rating_enabled","heli_chat_enabled","heli_classify_enabled","heli_solution_enabled","recovery_enabled"];
 const notice=(text,kind="info")=>{msg.textContent=text;msg.dataset.kind=kind;};
 const defaults={"max_active_tickets": 10, "auto_close_enabled": true, "auto_close_days": 3, "reopen_limit_enabled": true, "reopen_days": 3, "sla_warning_minutes": 30, "recovery_expiry_minutes": 15};
 const numbers=["max_active_tickets","auto_close_days","reopen_days","sla_warning_minutes","recovery_expiry_minutes"];
 keys.push(...Object.keys(defaults));
 const input=k=>document.getElementById("setting-"+k);
 const render=data=>keys.forEach(k=>{if(numbers.includes(k))input(k).value=data[k];else input(k).checked=data[k]===true;});
 try{render(await apiRequest("/admin/operating-settings"));fields.disabled=false;}catch(e){notice(e.message,"error");return;}
 document.getElementById("operating-default").onclick=()=>{render({...Object.fromEntries(keys.map(k=>[k,true])),...defaults});notice("Đã chọn mặc định. Nhấn Lưu cấu hình để áp dụng.");};
 form.addEventListener("submit",async e=>{e.preventDefault();const data=Object.fromEntries(keys.map(k=>[k,numbers.includes(k)?Number(input(k).value):input(k).checked]));fields.disabled=true;try{render(await apiRequest("/admin/operating-settings",{method:"PUT",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)}));notice("Đã lưu cấu hình thành công.","success");}catch(err){notice(err.message,"error");}finally{fields.disabled=false;}});
});


// SLA_ADMIN_V1
window.addEventListener('admin:authenticated', () => {
 const $=id=>document.getElementById('sla-admin-'+id), form=$('form');
 let selected=null, busy=false;
 const fields=['response','resolution','warning','escalation'];
 const keys=['response_target_minutes','resolution_target_minutes','warning_percent','escalation_percent'];
 function msg(t){$('message').textContent=t;}
 function cell(tr,v){const td=tr.insertCell();td.textContent=v??'—';return td;}
 async function load(){
  try {const data=await apiRequest('/admin/sla-policies'); $('rows').replaceChildren();$('history').replaceChildren();
   for(const item of data){const p=item.current,tr=$('rows').insertRow();cell(tr,item.priority_code+' – '+item.priority_name);cell(tr,p?.version_no);cell(tr,p?.response_target_minutes);cell(tr,p?.resolution_target_minutes);cell(tr,p?p.warning_percent+'%':null);cell(tr,p?p.escalation_percent+'%':null);
    const b=document.createElement('button');b.type='button';b.className='button button--secondary';b.textContent=p?'Chỉnh sửa':'Tạo chính sách';b.disabled=!item.is_active;b.onclick=()=>{selected=item;$('title').textContent=item.priority_name;fields.forEach((f,i)=>{$(f).value=p?.[keys[i]]??[30,240,80,150][i];});form.hidden=false;};tr.insertCell().append(b);
    for(const h of item.history){const line=document.createElement('p');line.textContent=`${item.priority_code} | v${h.version_no} | ${h.response_target_minutes}/${h.resolution_target_minutes} phút | ${h.warning_percent}% / ${h.escalation_percent}% | ${new Date(h.effective_from).toLocaleString('vi-VN', {day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23", second: "2-digit"})} – ${h.effective_to?new Date(h.effective_to).toLocaleString('vi-VN', {day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23", second: "2-digit"}):'Chưa kết thúc'}`;$('history').append(line);}
   } msg('');
  }catch(e){msg(e.message+' (HTTP '+(e.status||'—')+')');}
 }
 $('refresh').onclick=()=>{if(!busy){form.hidden=true;selected=null;load();}};
 $('cancel').onclick=()=>{if(!busy){form.hidden=true;selected=null;}};
 form.addEventListener('submit',async e=>{e.preventDefault();if(!selected||busy)return;const payload={expected_version:selected.latest_version};fields.forEach((f,i)=>payload[keys[i]]=Number($(f).value));if(payload.resolution_target_minutes<payload.response_target_minutes){msg('Thời hạn giải quyết phải lớn hơn hoặc bằng thời hạn phản hồi.');return;}if(!confirm('Tạo phiên bản SLA mới?'))return;busy=true;const submit=form.querySelector('[type=submit]');submit.disabled=true;try{await apiRequest('/admin/sla-policies/'+selected.priority_id+'/versions',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify(payload)});form.hidden=true;selected=null;await load();}catch(e){msg(e.message+' (HTTP '+(e.status||'—')+')');}finally{busy=false;submit.disabled=false;}});
 load();
});

/* reset-password-feedback-fix */

// OPERATING_HISTORY_GD6
window.addEventListener('admin:authenticated',()=>{
 const $=id=>document.getElementById(id), panel=$('operating-history'); if(!panel)return;
 let page=1, busy=false;
 const prev=$('oh-prev'), next=$('oh-next'), rows=$('oh-rows'), status=$('oh-status');
 const fmt=v=>typeof v==='boolean'?(v?'Bật':'Tắt'):String(v);
 async function load(){
  if(busy)return; busy=true; prev.disabled=next.disabled=true; rows.replaceChildren(); status.textContent='Đang tải...';
  try{
   const params=new URLSearchParams({page:String(page),group:$('oh-group').value,q:$('oh-q').value.trim()});
   if($('oh-from').value)params.set('from_date',$('oh-from').value);
   if($('oh-to').value)params.set('to_date',$('oh-to').value);
   const data=await apiRequest('/admin/operating-settings/history?'+params);
   for(const item of data.items){
    const tr=rows.insertRow(), label=document.querySelector('label[for="setting-'+item.key+'"]');
    const values=[new Date(item.created_at).toLocaleString('vi-VN',{timeZone:'Asia/Ho_Chi_Minh', day: "2-digit", month: "2-digit", year: "numeric", hour: "2-digit", minute: "2-digit", hourCycle: "h23", second: "2-digit"}),item.actor+(item.email?' ('+item.email+')':''),label?.textContent||item.key,fmt(item.old),fmt(item.new)];
    values.forEach((v,i)=>{const td=tr.insertCell();td.textContent=v;if(i===3)td.className='oh-old';if(i===4)td.className='oh-new';});
   }
   status.textContent=data.total?`Trang ${page} / ${Math.ceil(data.total/20)} · ${data.total} thay đổi`:'Không có thay đổi phù hợp.';
   prev.disabled=page<=1;next.disabled=page*20>=data.total;
  }catch(e){status.textContent=e.message;}finally{busy=false;}
 }
 $('operating-history-open').onclick=()=>{panel.hidden=!panel.hidden;if(!panel.hidden){page=1;load();}};
 $('operating-history-filter').onsubmit=e=>{e.preventDefault();if(!busy){page=1;load();}};
 prev.onclick=()=>{if(!busy&&page>1){page--;load();}};next.onclick=()=>{if(!busy){page++;load();}};
 $('operating-form').addEventListener('submit',()=>{if(!panel.hidden){panel.hidden=true;}});
});
