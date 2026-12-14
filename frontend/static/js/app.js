
document.addEventListener("DOMContentLoaded", () => {

    // =================================
    // DOM ELEMENTS
    // =================================

    const totalAgents = document.getElementById("total-agents");
    const totalTasks = document.getElementById("total-tasks");
    const completedTasks = document.getElementById("completed-tasks");
    const failedTasks = document.getElementById("failed-tasks");

    const agentList = document.getElementById("agent-list");
    const recentTasks = document.getElementById("recent-tasks");
    const dashboardPage = document.getElementById("dashboard-page");
    const libraryPage = document.getElementById("agent-library-page");
    const taskHistoryPage = document.getElementById("task-history-page");
    const automationPage = document.getElementById("automations-page");

    // Task History elements
    const historyTaskList = document.getElementById("task-history-list");
    const taskSearch = document.getElementById("task-search");
    const taskStatusFilter = document.getElementById("task-status-filter");
    const refreshTasksButton = document.getElementById("refresh-tasks-button");

    const historyTotalTasks = document.getElementById("history-total-tasks");
    const historyPendingTasks = document.getElementById("history-pending-tasks");
    const historyProcessingTasks = document.getElementById("history-processing-tasks");
    const historyCompletedTasks = document.getElementById("history-completed-tasks");
    const historyFailedTasks = document.getElementById("history-failed-tasks");

let allTasks = [];
let allAutomations = [];

    // Automation statistics elements
    const totalAutomations = document.getElementById("total-automations");
    const activeAutomations = document.getElementById("active-automations");
    const automationCompleted = document.getElementById("automation-completed");
    const automationFailed = document.getElementById("automation-failed");

    
    const libraryAgentList = document.getElementById("library-agent-list");
    const agentSearch = document.getElementById("agent-search");
    const categoryFilter = document.getElementById("category-filter");

    const pageTitle = document.querySelector(".topbar h2");
    const breadcrumb = document.querySelector(".breadcrumb");

    let allAgents = [];

    // =================================
    // UTILITY FUNCTIONS
    // =================================

    function escapeHTML(value) {
        return String(value ?? "").replace(/[&<>"']/g, char => ({
            "&": "&amp;",
            "<": "&lt;",
            ">": "&gt;",
            '"': "&quot;",
            "'": "&#39;"
        })[char]);
    }

    function showToast(message) {
        let toast = document.getElementById("app-toast");

        if (!toast) {
            toast = document.createElement("div");
            toast.id = "app-toast";
            toast.className = "app-toast";
            document.body.appendChild(toast);
        }

        toast.textContent = message;
        toast.classList.add("show");

        clearTimeout(window.toastTimeout);

        window.toastTimeout = setTimeout(() => {
            toast.classList.remove("show");
        }, 3000);
    }

    // =================================
    // MODAL FUNCTIONS
    // =================================

    function closeModal(modal) {
        if (modal) {
            modal.remove();
        }
    }

    function createModal(content, id) {
        const existingModal = document.getElementById(id);

        if (existingModal) {
            existingModal.remove();
        }

        const modal = document.createElement("div");

        modal.className = "agent-modal-overlay";
        modal.id = id;

        modal.innerHTML = content;

        document.body.appendChild(modal);

        modal.addEventListener("click", event => {
            if (event.target === modal) {
                closeModal(modal);
            }
        });

        return modal;
    }

    // =================================
    // PAGE NAVIGATION
    // =================================

    function showPage(page) {

    dashboardPage.hidden = page !== "dashboard";
    libraryPage.hidden = page !== "agents";
    taskHistoryPage.hidden = page !== "history";
    automationPage.hidden = page !== "automations";

    const titles = {
        dashboard: "Dashboard",
        agents: "Agent Library",
        history: "Task History",
        automations: "Automations"
    };

    const title = titles[page] || "Dashboard";

    pageTitle.textContent = title;
    breadcrumb.textContent = "Workspace / " + title;

    document.querySelectorAll(".nav-link").forEach(link => {

        const label = link.lastChild.textContent.trim();

        const isActive =
            (page === "dashboard" && label === "Dashboard") ||
            (page === "agents" && label === "Agent Library") ||
            (page === "history" && label === "Task History") ||
            (page === "automations" && label === "Automations");

        link.classList.toggle("active", isActive);
    });

    if (page === "agents") {
        renderAgentLibrary();
    }

    if (page === "history") {
        renderTaskHistory();
    }

    window.scrollTo(0, 0);
    }
    // =================================
    // LOAD AGENTS FROM FASTAPI
    // =================================

    async function loadAgents() {

        try {

            const response = await fetch("/api/agents");

            if (!response.ok) {
                throw new Error("Unable to load agents");
            }

            allAgents = await response.json();

            totalAgents.textContent = allAgents.length;

            renderDashboardAgents();
            populateCategoryFilter();
            renderAgentLibrary();

        } catch (error) {

            console.error("Agent loading error:", error);

            agentList.innerHTML = `
                <div class="empty-state">
                    <h4>Unable to load agents</h4>
                    <p>Check your backend connection.</p>
                </div>
            `;

            libraryAgentList.innerHTML = `
                <div class="library-empty">
                    <h3>Unable to load agents</h3>
                    <p>Please check your backend connection and try refreshing.</p>
                </div>
            `;
        }
    }

    // =================================
    // DASHBOARD AGENT LIST
    // =================================

    function renderDashboardAgents() {

        if (allAgents.length === 0) {

            agentList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">◈</div>
                    <h4>No agents available yet</h4>
                    <p>Your automation agents will appear here.</p>
                </div>
            `;

            return;
        }

        agentList.innerHTML = allAgents.slice(0, 4).map(agent => `

            <div class="agent-item">

                <div class="agent-avatar">◈</div>

                <div class="agent-info">
                    <strong>${escapeHTML(agent.name)}</strong>
                    <small>${escapeHTML(agent.category || "General")}</small>
                </div>

                <span class="agent-status ${agent.is_active ? "active" : "inactive"}">
                    ${agent.is_active ? "Active" : "Inactive"}
                </span>

            </div>

        `).join("");
    }

    // =================================
    // CATEGORY FILTER
    // =================================

    function populateCategoryFilter() {

        const selectedCategory = categoryFilter.value;

        const categories = [
            ...new Set(
                allAgents
                    .map(agent => agent.category || "General")
                    .filter(Boolean)
            )
        ].sort();

        categoryFilter.innerHTML = `
            <option value="all">All Categories</option>

            ${categories.map(category => `
                <option value="${escapeHTML(category)}">
                    ${escapeHTML(category)}
                </option>
            `).join("")}
        `;

        if (categories.includes(selectedCategory)) {
            categoryFilter.value = selectedCategory;
        }
    }

    // =================================
    // AGENT LIBRARY
    // =================================

    function renderAgentLibrary() {

        if (!libraryAgentList) return;

        const searchTerm = agentSearch.value.trim().toLowerCase();
        const selectedCategory = categoryFilter.value;

        const filteredAgents = allAgents.filter(agent => {

            const name = (agent.name || "").toLowerCase();
            const description = (agent.description || "").toLowerCase();
            const category = agent.category || "General";

            const matchesSearch =
                name.includes(searchTerm) ||
                description.includes(searchTerm);

            const matchesCategory =
                selectedCategory === "all" ||
                category === selectedCategory;

            return matchesSearch && matchesCategory;
        });

        if (filteredAgents.length === 0) {

            libraryAgentList.innerHTML = `
                <div class="library-empty">
                    <h3>No agents found</h3>
                    <p>Try another search or category.</p>
                </div>
            `;

            return;
        }

        libraryAgentList.innerHTML = filteredAgents.map(agent => `

            <article class="library-agent-card">

                <div class="library-card-header">

                    <div class="library-card-icon">◈</div>

                    <span class="agent-status ${agent.is_active ? "active" : "inactive"}">
                        ${agent.is_active ? "Active" : "Inactive"}
                    </span>

                </div>

                <h3>${escapeHTML(agent.name)}</h3>

                <p class="agent-description">
                    ${escapeHTML(agent.description || "No description provided.")}
                </p>

                <span class="library-agent-category">
                    ${escapeHTML(agent.category || "General")}
                </span>

                <div class="library-card-footer">

                    <small>Agent ID: #${agent.id}</small>

                    <button
                        class="agent-details-button"
                        data-agent-id="${agent.id}"
                    >
                        View Details
                    </button>

                </div>

            </article>

        `).join("");
    }

    // Search agents
    agentSearch.addEventListener("input", renderAgentLibrary);

    // Filter agents by category
    categoryFilter.addEventListener("change", renderAgentLibrary);

    // =================================
    // VIEW AGENT DETAILS
    // =================================

    libraryAgentList.addEventListener("click", event => {

        const button = event.target.closest(".agent-details-button");

        if (!button) return;

        const agentId = Number(button.dataset.agentId);

        const agent = allAgents.find(item => item.id === agentId);

        if (!agent) return;

        const modal = createModal(`
            <div class="agent-modal">

                <div class="agent-modal-header">

                    <div>
                        <h2>Agent Details</h2>
                        <p>Information about this automation agent.</p>
                    </div>

                    <button type="button" class="modal-close" id="close-details-modal">
                        &times;
                    </button>

                </div>

                <div class="agent-details-content">

                    <div class="detail-row">
                        <span>Agent Name</span>
                        <strong>${escapeHTML(agent.name)}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Agent ID</span>
                        <strong>#${agent.id}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Category</span>
                        <strong>${escapeHTML(agent.category || "General")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Description</span>
                        <strong>${escapeHTML(agent.description || "Not provided")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Status</span>
                        <strong class="${agent.is_active ? "active-text" : "inactive-text"}">
                            ${agent.is_active ? "Active" : "Inactive"}
                        </strong>
                    </div>

                </div>

                <div class="agent-modal-actions">
                    <button type="button" id="close-details-button">
                        Close
                    </button>
                </div>

            </div>
        `, "agent-details-modal");

        modal.querySelector("#close-details-modal")
            .addEventListener("click", () => closeModal(modal));

        modal.querySelector("#close-details-button")
            .addEventListener("click", () => closeModal(modal));
    });
    // =================================
    // LOAD AUTOMATIONS FROM FASTAPI
    // =================================

    async function loadAutomations() {

        try {

            const response = await fetch("/api/automations/");

            if (!response.ok) {
                throw new Error("Unable to load automations.");
            }

            allAutomations = await response.json();

            // Update automation statistics
            totalAutomations.textContent = allAutomations.length;

            activeAutomations.textContent = allAutomations.filter(
                automation => automation.is_active
            ).length;

            console.log("Automations loaded:", allAutomations);
            renderAutomations();

        } catch (error) {

            console.error("Automation loading error:", error);

            showToast(error.message);
        }
    }
    // =================================
    // RENDER AUTOMATION CARDS
    // =================================

    function renderAutomations() {

        const automationList = document.getElementById("automation-list");
        const searchInput = document.getElementById("automation-search");
        const statusFilter = document.getElementById("automation-status-filter");

        const searchTerm = searchInput.value.trim().toLowerCase();
        const selectedStatus = statusFilter.value;

        const filteredAutomations = allAutomations.filter(automation => {

            const name = (automation.name || "").toLowerCase();
            const description = (automation.description || "").toLowerCase();

            const matchesSearch =
                name.includes(searchTerm) ||
                description.includes(searchTerm);

            const matchesStatus =
                selectedStatus === "all" ||
                (selectedStatus === "active" && automation.is_active) ||
                (selectedStatus === "inactive" && !automation.is_active);

            return matchesSearch && matchesStatus;
        });

        if (filteredAutomations.length === 0) {

            automationList.innerHTML = `
                <div class="empty-state">
                    <div class="empty-icon">⇄</div>
                    <h3>No automations found</h3>
                    <p>Try changing your search or filter.</p>
                </div>
            `;

            return;
        }

        automationList.innerHTML = filteredAutomations.map(automation => {

            const agent = allAgents.find(
                item => item.id === automation.agent_id
            );

            return `
                <div class="automation-card">

                    <div class="automation-card-header">
                        <h3>${escapeHTML(automation.name)}</h3>

                        <span class="agent-status ${automation.is_active ? "active" : "inactive"}">
                            ${automation.is_active ? "Active" : "Inactive"}
                        </span>
                    </div>

                    <p>${escapeHTML(automation.description || "No description provided.")}</p>

                    <div class="automation-card-details">
                        <span>Agent: ${escapeHTML(agent?.name || "Unknown Agent")}</span>
                        <span>Execution: ${escapeHTML(automation.trigger_type)}</span>
                    </div>

                    <div class="automation-card-footer">
                        <small>Automation ID: #${automation.id}</small>
                        <small>${new Date(automation.created_at).toLocaleDateString()}</small>
                    </div>

                </div>
            `;

        }).join("");
    }
        // =================================
    // AUTOMATION SEARCH AND FILTERS
    // =================================

    const automationSearch = document.getElementById("automation-search");
    const automationStatusFilter = document.getElementById("automation-status-filter");

    automationSearch.addEventListener("input", renderAutomations);

    automationStatusFilter.addEventListener("change", renderAutomations);
    // =================================
    // LOAD TASKS FROM FASTAPI
    // =================================

    async function loadTasks() {

        try {

            const response = await fetch("/api/tasks");

            if (!response.ok) {
                throw new Error("Unable to load tasks");
            }

            const tasks = await response.json();

            totalTasks.textContent = tasks.length;

            completedTasks.textContent = tasks.filter(
                task => task.status === "completed"
            ).length;

            failedTasks.textContent = tasks.filter(
                task => task.status === "failed"
            ).length;

            if (tasks.length === 0) {

                recentTasks.innerHTML = `
                    <tr>
                        <td colspan="5" class="empty-table">
                            No tasks available yet.
                        </td>
                    </tr>
                `;

                return;
            }

            const agentNames = {};

            allAgents.forEach(agent => {
                agentNames[agent.id] = agent.name;
            });

            recentTasks.innerHTML = tasks.slice(0, 5).map(task => {

                const date = task.created_at
                    ? new Date(task.created_at).toLocaleString()
                    : "Not available";

                return `
                    <tr>

                        <td>#${task.id}</td>

                        <td>
                            ${escapeHTML(agentNames[task.agent_id] || "Unknown Agent")}
                        </td>

                        <td>${escapeHTML(task.task_name)}</td>

                        <td>
                            <span class="task-status ${escapeHTML(task.status)}">
                                ${escapeHTML(task.status)}
                            </span>
                        </td>

                        <td>${escapeHTML(date)}</td>

                    </tr>
                `;

            }).join("");

        } catch (error) {

            console.error("Task loading error:", error);

            recentTasks.innerHTML = `
                <tr>
                    <td colspan="5" class="empty-table">
                        Unable to load task information.
                    </td>
                </tr>
            `;
        }
    }

// =================================
// TASK HISTORY
// =================================

async function loadTaskHistory() {

    historyTaskList.innerHTML = `
        <tr>
            <td colspan="6" class="empty-table">
                Loading tasks...
            </td>
        </tr>
    `;

    try {

        const response = await fetch("/api/tasks");

        if (!response.ok) {
            throw new Error("Unable to load task history.");
        }

        allTasks = await response.json();

        updateTaskStatistics();
        renderTaskHistory();

    } catch (error) {

        console.error("Task history error:", error);

        historyTaskList.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    Unable to load task history.
                </td>
            </tr>
        `;

        showToast(error.message);
    }
}


// Update task statistics

function updateTaskStatistics() {

    historyTotalTasks.textContent = allTasks.length;

    historyPendingTasks.textContent =
        allTasks.filter(task => task.status === "pending").length;

    historyProcessingTasks.textContent =
        allTasks.filter(task => task.status === "processing").length;

    historyCompletedTasks.textContent =
        allTasks.filter(task => task.status === "completed").length;

    historyFailedTasks.textContent =
        allTasks.filter(task => task.status === "failed").length;
}


// Display task records

function renderTaskHistory() {

    const searchTerm = taskSearch.value.trim().toLowerCase();
    const selectedStatus = taskStatusFilter.value;

    const agentNames = {};

    allAgents.forEach(agent => {
        agentNames[agent.id] = agent.name;
    });

    const filteredTasks = allTasks.filter(task => {

        const agentName =
            agentNames[task.agent_id] || "Unknown Agent";

        const taskName = (task.task_name || "").toLowerCase();

        const matchesSearch =
            taskName.includes(searchTerm) ||
            agentName.toLowerCase().includes(searchTerm);

        const matchesStatus =
            selectedStatus === "all" ||
            task.status === selectedStatus;

        return matchesSearch && matchesStatus;
    });

    if (filteredTasks.length === 0) {

        historyTaskList.innerHTML = `
            <tr>
                <td colspan="6" class="empty-table">
                    No matching tasks found.
                </td>
            </tr>
        `;

        return;
    }

    historyTaskList.innerHTML = filteredTasks.map(task => {

        const agentName =
            agentNames[task.agent_id] || "Unknown Agent";

        const date = task.created_at
            ? new Date(task.created_at).toLocaleString()
            : "Not available";

        return `
            <tr>

                <td>#${task.id}</td>

                <td>${escapeHTML(agentName)}</td>

                <td>${escapeHTML(task.task_name)}</td>

                <td>
                    <span class="task-status ${escapeHTML(task.status)}">
                        ${escapeHTML(task.status)}
                    </span>
                </td>

                <td>${escapeHTML(date)}</td>

                <td>
                    <button
                        class="agent-details-button task-details-button"
                        data-task-id="${task.id}"
                    >
                        View Details
                    </button>
                </td>

            </tr>
        `;

    }).join("");
}


// Search and status filtering

taskSearch.addEventListener("input", renderTaskHistory);

taskStatusFilter.addEventListener("change", renderTaskHistory);


// Refresh task history

refreshTasksButton.addEventListener("click", async () => {

    await loadTasks();
    await loadTaskHistory();

    showToast("Task history refreshed.");

});


// View individual task details

historyTaskList.addEventListener("click", async event => {

    const button = event.target.closest(".task-details-button");

    if (!button) return;

    const taskId = Number(button.dataset.taskId);

    try {

        const response = await fetch(`/api/tasks/${taskId}`);

        const result = await response.json();

        if (!response.ok) {
            throw new Error(result.detail || "Unable to load task details.");
        }

        const task = result.task || result;

        const history = result.history || result.processing_history || [];

        const historyHTML = history.length
            ? history.map(item => `
                <div class="detail-row">
                    <span>${escapeHTML(item.action || "Activity")}</span>
                    <strong>${escapeHTML(item.details || "No additional details")}</strong>
                </div>
            `).join("")
            : `<p>No processing history available.</p>`;

        const modal = createModal(`

            <div class="agent-modal">

                <div class="agent-modal-header">

                    <div>
                        <h2>Task Details #${task.id}</h2>
                        <p>Task execution information.</p>
                    </div>

                    <button type="button" class="modal-close" id="close-task-modal">
                        &times;
                    </button>

                </div>

                <div class="agent-details-content">

                    <div class="detail-row">
                        <span>Task ID</span>
                        <strong>#${task.id}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Operation</span>
                        <strong>${escapeHTML(task.task_name || "Not available")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Status</span>
                        <strong>${escapeHTML(task.status || "Unknown")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Created At</span>
                        <strong>${escapeHTML(task.created_at || "Not available")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Completed At</span>
                        <strong>${escapeHTML(task.completed_at || "Not completed")}</strong>
                    </div>

                    <div class="detail-row">
                        <span>Error Information</span>
                        <strong>${escapeHTML(task.error || task.error_message || "No errors recorded")}</strong>
                    </div>

                    <h3>Processing History</h3>

                    ${historyHTML}

                </div>

                <div class="agent-modal-actions">
                    <button type="button" id="close-task-details">
                        Close
                    </button>
                </div>

            </div>

        `, "task-details-modal");

        modal.querySelector("#close-task-modal")
            .addEventListener("click", () => closeModal(modal));

        modal.querySelector("#close-task-details")
            .addEventListener("click", () => closeModal(modal));

    } catch (error) {

        console.error("Task details error:", error);
        showToast(error.message);

    }

});

// =================================
// SIDEBAR NAVIGATION
// =================================

    document.querySelectorAll(".nav-link").forEach(link => {

        link.addEventListener("click", event => {

            event.preventDefault();

            const label = link.lastChild.textContent.trim();

            if (label === "Dashboard") {
                showPage("dashboard");
            }

            else if (label === "Agent Library") {
                showPage("agents");
            }

            else if (label === "Task History") {
                showPage("history");
                loadTaskHistory();
            }

            else if (label === "Automations") {
                showPage("automations");
            }

            else {
                showToast(label + " page is coming soon.");
            }

        });

    });
    // =================================
    // DASHBOARD BUTTONS
    // =================================

    // Dashboard New Automation button
    const newAutomationButton = document.querySelector(
        "#dashboard-page .primary-button"
    );

    if (newAutomationButton) {
        newAutomationButton.addEventListener("click", () => {
            showPage("automations");
        });
    }

    // Automations page Create Automation button
    const createAutomationButton = document.getElementById(
        "create-automation-button"
    );

    if (createAutomationButton) {
        createAutomationButton.addEventListener("click", () => {

            const agentOptions = allAgents.map(agent => `
                <option value="${agent.id}">
                    ${escapeHTML(agent.name)}
                </option>
            `).join("");

            const modal = createModal(`
                <div class="agent-modal">

                    <div class="agent-modal-header">
                        <div>
                            <h2>Create Automation</h2>
                            <p>Configure a new automation workflow.</p>
                        </div>

                        <button type="button" class="modal-close"
                            id="close-automation-modal">
                            &times;
                        </button>
                    </div>

                    <form id="create-automation-form">

                        <label for="automation-name">
                            Automation Name
                        </label>

                        <input
                            type="text"
                            id="automation-name"
                            placeholder="e.g. Monthly Excel Cleanup"
                            required
                        >

                        <label for="automation-description">
                            Description
                        </label>

                        <textarea
                            id="automation-description"
                            placeholder="Describe what this automation should do..."
                            rows="3"
                        ></textarea>

                        <label for="automation-agent">
                            Select Agent
                        </label>

                        <select id="automation-agent" required>
                            <option value="">Choose an agent</option>
                            ${agentOptions}
                        </select>

                        <label for="automation-trigger">
                            Execution Type
                        </label>

                        <select id="automation-trigger">
                            <option value="manual">Manual Execution</option>
                        </select>

                        <div class="agent-modal-actions">

                            <button type="button" id="cancel-automation">
                                Cancel
                            </button>

                            <button type="submit" id="save-automation">
                                Create Automation
                            </button>

                        </div>

                    </form>
                </div>
            `, "create-automation-modal");

            modal.querySelector("#close-automation-modal")
                .addEventListener("click", () => closeModal(modal));

            modal.querySelector("#cancel-automation")
                .addEventListener("click", () => closeModal(modal));

           
            modal.querySelector("#create-automation-form")
                .addEventListener("submit", async event => {

                    event.preventDefault();

                    const submitButton = modal.querySelector("#save-automation");

                    // Collect form data
                    const automationData = {
                        name: modal.querySelector("#automation-name").value.trim(),

                        description: modal.querySelector("#automation-description").value.trim(),

                        agent_id: Number(
                            modal.querySelector("#automation-agent").value
                        ),

                        trigger_type: modal.querySelector("#automation-trigger").value
                    };

                    // Validate form data
                    if (
                        !automationData.name ||
                        !automationData.agent_id
                    ) {
                        showToast("Please complete all required fields.");
                        return;
                    }

                    // Prevent multiple submissions
                    submitButton.disabled = true;
                    submitButton.textContent = "Creating...";

                    try {

                        // Send data to FastAPI
                        const response = await fetch("/api/automations/", {
                            method: "POST",

                            headers: {
                                "Content-Type": "application/json"
                            },

                            body: JSON.stringify(automationData)
                        });

                        const result = await response.json();

                        if (!response.ok) {
                            throw new Error(
                                result.detail || "Automation creation failed."
                            );
                        }

                        // Close modal after successful creation
                        closeModal(modal);

                        showToast(
                            `Automation "${result.name}" created successfully!`
                        );

                        console.log("Created automation:", result);

                    } catch (error) {

                        console.error("Automation creation error:", error);

                        showToast(error.message);

                        submitButton.disabled = false;
                        submitButton.textContent = "Create Automation";
                    }

                });

        });
    }
    // Quick Actions
    document.querySelectorAll(".action-item").forEach(button => {
        button.addEventListener("click", () => {
            const action = button.querySelector("strong").textContent;

            if (action === "Explore Agents") {
                showPage("agents");
            } else if (action === "View Task History") {
                showPage("history");
                loadTaskHistory();
            } else {
                showToast(action + " feature is coming soon.");
            }
        });
    });    // =================================
    // REGISTER NEW AGENT
    // =================================

    document.getElementById("add-agent-button")
        .addEventListener("click", () => {

            const modal = createModal(`

                <div class="agent-modal">

                    <div class="agent-modal-header">

                        <div>
                            <h2>Register New Agent</h2>
                            <p>Add a new automation agent to AgentHub.</p>
                        </div>

                        <button type="button" class="modal-close" id="close-agent-modal">
                            &times;
                        </button>

                    </div>

                    <form id="register-agent-form">

                        <label for="new-agent-name">Agent Name</label>

                        <input
                            type="text"
                            id="new-agent-name"
                            placeholder="e.g. PDF Automation Agent"
                            maxlength="100"
                            required
                        >

                        <label for="new-agent-description">Description</label>

                        <textarea
                            id="new-agent-description"
                            placeholder="Describe what this agent does..."
                            rows="3"
                            maxlength="500"
                            required
                        ></textarea>

                        <label for="new-agent-category">Category</label>

                        <select id="new-agent-category" required>

                            <option value="">Select Category</option>
                            <option value="Data Processing">Data Processing</option>
                            <option value="File Management">File Management</option>
                            <option value="Data Validation">Data Validation</option>
                            <option value="PDF">PDF Processing</option>
                            <option value="Text Processing">Text Processing</option>
                            <option value="Data Conversion">Data Conversion</option>
                            <option value="Data Analysis">Data Analysis</option>
                            <option value="Machine Learning">Machine Learning</option>
                            <option value="General">General</option>

                        </select>

                        <div class="agent-modal-actions">

                            <button type="button" id="cancel-agent-modal">
                                Cancel
                            </button>

                            <button type="submit" class="primary-button" id="submit-agent-button">
                                Register Agent
                            </button>

                        </div>

                    </form>

                </div>

            `, "register-agent-modal");

            const form = modal.querySelector("#register-agent-form");

            const closeButton = modal.querySelector("#close-agent-modal");
            const cancelButton = modal.querySelector("#cancel-agent-modal");

            closeButton.addEventListener("click", () => closeModal(modal));
            cancelButton.addEventListener("click", () => closeModal(modal));

            form.addEventListener("submit", async event => {

                event.preventDefault();

                const submitButton = modal.querySelector("#submit-agent-button");

                const agentData = {
                    name: modal.querySelector("#new-agent-name").value.trim(),
                    description: modal.querySelector("#new-agent-description").value.trim(),
                    category: modal.querySelector("#new-agent-category").value
                };

                if (!agentData.name || !agentData.description || !agentData.category) {
                    showToast("Please complete all fields.");
                    return;
                }

                submitButton.disabled = true;
                submitButton.textContent = "Registering...";

                try {

                    const response = await fetch("/api/agents", {
                        method: "POST",
                        headers: {
                            "Content-Type": "application/json"
                        },
                        body: JSON.stringify(agentData)
                    });

                    const result = await response.json();

                    if (!response.ok) {
                        throw new Error(
                            result.detail || "Agent registration failed."
                        );
                    }

                    closeModal(modal);

                    await loadAgents();
                    await loadTasks();

                    showPage("agents");

                    showToast("Agent registered successfully!");

                } catch (error) {

                    console.error("Agent registration error:", error);

                    showToast(error.message);

                    submitButton.disabled = false;
                    submitButton.textContent = "Register Agent";
                }
            });
        });

    // =================================
    // INITIALIZE DASHBOARD
    // =================================

    async function initializeDashboard() {

        await loadAgents();
        await loadTasks();
        await loadAutomations();

        showPage("dashboard");
    }

    initializeDashboard();

});