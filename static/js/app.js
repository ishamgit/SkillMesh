const state = {
    students: [],
    roles: [],
    skills: [],
    currentUserId: null,
    dashboard: null,
    activeQuiz: null,
};

async function api(url, options = {}) {
    const res = await fetch(url, {
        headers: { "Content-Type": "application/json" },
        ...options,
    });
    const data = await res.json();
    if (!res.ok) {
        throw new Error(data.error || "Request failed");
    }
    return data;
}

function showToast(message) {
    const toast = document.getElementById("toast");
    toast.textContent = message;
    toast.classList.remove("hidden");
    clearTimeout(window.__toastTimer);
    window.__toastTimer = setTimeout(() => toast.classList.add("hidden"), 3800);
}

function escapeHtml(text) {
    return String(text ?? "")
        .replaceAll("&", "&amp;")
        .replaceAll("<", "&lt;")
        .replaceAll(">", "&gt;")
        .replaceAll('"', "&quot;");
}

function statusBadge(status) {
    const map = {
        "Verified Ready": "badge-success",
        "Unverified": "badge-info",
        "Needs Growth": "badge-warn",
        "Missing": "badge-danger",
    };
    return `<span class="badge ${map[status] || "badge-info"}">${escapeHtml(status)}</span>`;
}

function levelBars(current, required) {
    let html = `<div class="level-bars" title="Current L${current} / Target L${required}">`;
    for (let i = 1; i <= 5; i++) {
        const filled = i <= current ? "filled" : "";
        const target = i === required ? "target-marker" : "";
        html += `<span class="level-pip ${filled} ${target}"></span>`;
    }
    html += `<span class="muted" style="margin-left:6px;">L${current}/L${required}</span></div>`;
    return html;
}

async function init() {
    bindEvents();
    await loadMetadata();
    if (state.students.length > 0) {
        state.currentUserId = state.students[0].id;
        document.getElementById("studentSelect").value = state.currentUserId;
        await loadDashboard();
    }
    await loadAnalytics();
}

async function loadMetadata() {
    const [rolesData, skillsData, studentsData] = await Promise.all([
        api("/api/roles"),
        api("/api/skills"),
        api("/api/students"),
    ]);
    state.roles = rolesData.roles;
    state.skills = skillsData.skills;
    state.students = studentsData.students;

    const studentSelect = document.getElementById("studentSelect");
    studentSelect.innerHTML = state.students
        .map((s) => `<option value="${s.id}">${escapeHtml(s.name)} (${s.readiness_percent}%)</option>`)
        .join("");

    const roleSelect = document.getElementById("roleSelect");
    const newStudentRole = document.getElementById("newStudentRole");
    const roleOptions = state.roles
        .map((r) => `<option value="${r.id}">${escapeHtml(r.title)}</option>`)
        .join("");
    roleSelect.innerHTML = roleOptions;
    newStudentRole.innerHTML = roleOptions;

    const manualSkillSelect = document.getElementById("manualSkillSelect");
    manualSkillSelect.innerHTML = state.skills
        .map((s) => `<option value="${s.id}">${escapeHtml(s.name)} (${escapeHtml(s.category)})</option>`)
        .join("");
}

async function loadDashboard() {
    if (!state.currentUserId) return;
    const data = await api(`/api/students/${state.currentUserId}/dashboard`);
    state.dashboard = data;

    const { student, readiness, skills_gap, github_evidence, roadmap, recent_attempts } = data;
    document.getElementById("roleSelect").value = student.target_role_id || "";
    document.getElementById("studentNameHeading").textContent = `${student.name} → ${student.target_role_title || "No Role"}`;
    document.getElementById("roleDescriptionText").textContent = student.target_role_description || "";
    document.getElementById("githubUsernameInput").value = student.github_username || "";
    document.getElementById("githubHandleLabel").textContent = student.github_username ? `@${student.github_username}` : "Not linked";

    const pct = Number(readiness.readiness_percent || 0);
    document.getElementById("readinessPercent").textContent = `${pct}%`;
    const circumference = 314.16;
    document.getElementById("gaugeFill").style.strokeDashoffset = circumference - (circumference * pct) / 100;

    document.getElementById("skillsAtTarget").textContent =
        `${readiness.skills_at_target || 0} / ${readiness.total_skills_required || 0}`;
    document.getElementById("verifiedCount").textContent = `${readiness.verified_ready_count || 0}`;
    document.getElementById("evidenceCount").textContent = `${github_evidence.length} repos`;

    renderGapTable(skills_gap);
    renderEvidence(github_evidence);
    renderAttempts(recent_attempts);
    renderRoadmap(roadmap);
}

function renderGapTable(gaps) {
    const tbody = document.getElementById("gapTableBody");
    if (!gaps.length) {
        tbody.innerHTML = `<tr><td colspan="5" class="muted">No skill requirements mapped for this role.</td></tr>`;
        return;
    }
    tbody.innerHTML = gaps.map((g) => `
        <tr>
            <td>
                <strong>${escapeHtml(g.skill_name)}</strong><br/>
                <small class="muted">${escapeHtml(g.category)} · source: ${escapeHtml(g.source)}</small>
            </td>
            <td>${g.weight}%</td>
            <td>${levelBars(g.current_level, g.required_level)}</td>
            <td>${statusBadge(g.gap_status)}</td>
            <td>
                ${g.has_quiz
                    ? `<button class="btn btn-primary btn-sm" onclick="openQuiz(${g.skill_id})">Take Quiz</button>`
                    : `<a class="btn btn-secondary btn-sm" href="${escapeHtml(g.resource_url)}" target="_blank" rel="noopener">Study</a>`
                }
            </td>
        </tr>
    `).join("");
}

function renderEvidence(evidence) {
    const list = document.getElementById("githubEvidenceList");
    if (!evidence.length) {
        list.innerHTML = `<li class="muted">No repository evidence synced yet.</li>`;
        return;
    }
    list.innerHTML = evidence.slice(0, 5).map((ev) => `
        <li>
            <a href="${escapeHtml(ev.repo_url)}" target="_blank" rel="noopener">${escapeHtml(ev.repo_name)}</a>
            <div class="muted">${escapeHtml(ev.skill_name)} · ${escapeHtml(ev.detected_language)} · ★ ${ev.stars}</div>
        </li>
    `).join("");
}

function renderAttempts(attempts) {
    const list = document.getElementById("attemptsList");
    if (!attempts.length) {
        list.innerHTML = `<li class="muted">No verification quizzes taken yet.</li>`;
        return;
    }
    list.innerHTML = attempts.slice(0, 5).map((a) => `
        <li>
            <strong>${escapeHtml(a.skill_name)}</strong> — ${a.score_percent}% (${a.correct_answers}/${a.total_questions})
            <span class="badge ${a.passed ? "badge-success" : "badge-danger"}" style="margin-left:6px;">
                ${a.passed ? "PASSED" : "RETRY"}
            </span>
        </li>
    `).join("");
}

function renderRoadmap(items) {
    const grid = document.getElementById("roadmapGrid");
    if (!items.length) {
        grid.innerHTML = `<p class="muted">Click "Generate / Refresh Roadmap" to create a prioritized 6-week plan.</p>`;
        return;
    }
    grid.innerHTML = items.map((item) => `
        <div class="roadmap-card">
            <div class="roadmap-top">
                <span class="badge badge-info">Week ${item.week_number}</span>
                <small class="muted">Priority ${item.priority_score}</small>
            </div>
            <strong>${escapeHtml(item.skill_name)}</strong>
            <p class="muted">${escapeHtml(item.action_title)}</p>
            <a href="${escapeHtml(item.resource_url)}" target="_blank" rel="noopener" class="muted" style="color:#38bdf8;">
                Resource: ${escapeHtml(item.resource_title)} ↗
            </a>
            <select onchange="updateRoadmapStatus(${item.id}, this.value)">
                <option value="pending" ${item.status === "pending" ? "selected" : ""}>Pending</option>
                <option value="in_progress" ${item.status === "in_progress" ? "selected" : ""}>In Progress</option>
                <option value="completed" ${item.status === "completed" ? "selected" : ""}>Completed</option>
            </select>
        </div>
    `).join("");
}

async function loadAnalytics() {
    const data = await api("/api/analytics/overview");
    document.getElementById("leaderboardBody").innerHTML = data.leaderboard.map((row) => `
        <tr>
            <td><strong>${escapeHtml(row.user_name)}</strong></td>
            <td>${escapeHtml(row.role_title)}</td>
            <td>${row.skills_at_target} / ${row.total_skills_required}</td>
            <td>${row.verified_ready_count}</td>
            <td><span class="badge badge-info">${row.readiness_percent}%</span></td>
        </tr>
    `).join("");

    document.getElementById("auditLogList").innerHTML = data.audit_log.map((log) => `
        <li>
            <strong>[${escapeHtml(log.action)}]</strong> ${escapeHtml(log.student_name || "System")} — ${escapeHtml(log.details)}
            <div class="muted">${escapeHtml(log.entity_type)} · ${escapeHtml(log.created_at)}</div>
        </li>
    `).join("");

    const presetContainer = document.getElementById("presetButtons");
    presetContainer.innerHTML = data.preset_queries.map((q, idx) => `
        <button class="btn btn-secondary btn-sm" data-preset-idx="${idx}">${escapeHtml(q.label)}</button>
    `).join("");

    presetContainer.querySelectorAll("button").forEach((btn) => {
        btn.addEventListener("click", () => {
            const q = data.preset_queries[Number(btn.dataset.presetIdx)];
            document.getElementById("sqlInput").value = q.sql;
            runSqlQuery();
        });
    });

    if (!document.getElementById("sqlInput").value && data.preset_queries.length) {
        document.getElementById("sqlInput").value = data.preset_queries[0].sql;
        await runSqlQuery();
    }
}

async function runSqlQuery() {
    const errBox = document.getElementById("sqlError");
    errBox.classList.add("hidden");
    const sql = document.getElementById("sqlInput").value;
    try {
        const res = await api("/api/analytics/query", {
            method: "POST",
            body: JSON.stringify({ sql }),
        });
        document.getElementById("sqlResultHead").innerHTML =
            `<tr>${res.columns.map((c) => `<th>${escapeHtml(c)}</th>`).join("")}</tr>`;
        document.getElementById("sqlResultBody").innerHTML = res.rows.length
            ? res.rows.map((r) => `<tr>${r.map((cell) => `<td>${escapeHtml(cell)}</td>`).join("")}</tr>`).join("")
            : `<tr><td colspan="${Math.max(1, res.columns.length)}" class="muted">Query returned 0 rows.</td></tr>`;
    } catch (err) {
        errBox.textContent = err.message;
        errBox.classList.remove("hidden");
    }
}

window.openQuiz = async function (skillId) {
    try {
        const quiz = await api(`/api/skills/${skillId}/quiz`);
        if (!quiz.questions.length) {
            showToast("No quiz questions found for this skill yet.");
            return;
        }
        state.activeQuiz = quiz;
        document.getElementById("quizTitle").textContent = `${quiz.skill.name} — Verification Quiz`;
        document.getElementById("quizSubtitle").textContent =
            `Score at least ${quiz.pass_threshold_percent}% to trigger SQL verification.`;

        const body = document.getElementById("quizBody");
        body.innerHTML = quiz.questions.map((q, idx) => `
            <div class="question-box">
                <p>${idx + 1}. ${escapeHtml(q.question_text)}</p>
                ${["A", "B", "C", "D"].map((opt) => `
                    <label class="option-label">
                        <input type="radio" name="q_${q.id}" value="${opt}" />
                        <span><strong>${opt}.</strong> ${escapeHtml(q["option_" + opt.toLowerCase()])}</span>
                    </label>
                `).join("")}
            </div>
        `).join("");

        document.getElementById("submitQuizBtn").classList.remove("hidden");
        document.getElementById("quizModal").classList.remove("hidden");
    } catch (err) {
        showToast(err.message);
    }
};

async function submitActiveQuiz() {
    if (!state.activeQuiz) return;
    const answers = {};
    for (const q of state.activeQuiz.questions) {
        const checked = document.querySelector(`input[name="q_${q.id}"]:checked`);
        if (checked) answers[q.id] = checked.value;
    }

    try {
        const res = await api(`/api/students/${state.currentUserId}/quiz/${state.activeQuiz.skill.id}`, {
            method: "POST",
            body: JSON.stringify({ answers }),
        });

        const body = document.getElementById("quizBody");
        body.innerHTML = `
            <div class="question-box">
                <p>Score: ${res.score_percent}% (${res.correct_answers}/${res.total_questions}) —
                    <span class="badge ${res.passed ? "badge-success" : "badge-danger"}">
                        ${res.passed ? "PASSED & VERIFIED VIA SQL TRIGGER" : "BELOW PASS THRESHOLD"}
                    </span>
                </p>
                <p class="muted">${res.passed
                    ? "SQL trigger trg_update_user_skill_on_pass updated user_skills and logged the result in audit_log."
                    : "Review the corrections below and try again."}</p>
            </div>
            ${res.breakdown.map((b, idx) => `
                <div class="question-box">
                    <p>${idx + 1}. ${escapeHtml(b.question_text)}</p>
                    <small class="${b.is_correct ? "badge badge-success" : "badge badge-danger"}">
                        Your answer: ${escapeHtml(b.submitted_option || "None")} · Correct: ${escapeHtml(b.correct_option)}
                    </small>
                </div>
            `).join("")}
        `;
        document.getElementById("submitQuizBtn").classList.add("hidden");
        await Promise.all([loadMetadata(), loadDashboard(), loadAnalytics()]);
        document.getElementById("studentSelect").value = state.currentUserId;
    } catch (err) {
        showToast(err.message);
    }
}

window.updateRoadmapStatus = async function (itemId, status) {
    try {
        await api(`/api/roadmap/${itemId}`, {
            method: "PATCH",
            body: JSON.stringify({ status }),
        });
        showToast("Roadmap progress updated.");
    } catch (err) {
        showToast(err.message);
    }
};

function bindEvents() {
    document.querySelectorAll(".tab-btn").forEach((btn) => {
        btn.addEventListener("click", () => {
            document.querySelectorAll(".tab-btn").forEach((b) => b.classList.remove("active"));
            document.querySelectorAll(".tab-panel").forEach((p) => p.classList.remove("active"));
            btn.classList.add("active");
            document.getElementById(btn.dataset.tab).classList.add("active");
        });
    });

    document.getElementById("studentSelect").addEventListener("change", async (e) => {
        state.currentUserId = Number(e.target.value);
        await loadDashboard();
    });

    document.getElementById("roleSelect").addEventListener("change", async (e) => {
        if (!state.currentUserId) return;
        await api(`/api/students/${state.currentUserId}/role`, {
            method: "PATCH",
            body: JSON.stringify({ target_role_id: Number(e.target.value) }),
        });
        await Promise.all([loadMetadata(), loadDashboard(), loadAnalytics()]);
        document.getElementById("studentSelect").value = state.currentUserId;
        showToast("Target role updated and SQL gap view refreshed.");
    });

    document.getElementById("saveSkillBtn").addEventListener("click", async () => {
        const skillId = Number(document.getElementById("manualSkillSelect").value);
        const level = Number(document.getElementById("manualLevelSelect").value);
        await api(`/api/students/${state.currentUserId}/skills`, {
            method: "POST",
            body: JSON.stringify({ skill_id: skillId, proficiency_level: level }),
        });
        await Promise.all([loadMetadata(), loadDashboard(), loadAnalytics()]);
        document.getElementById("studentSelect").value = state.currentUserId;
        showToast("Skill proficiency saved.");
    });

    const handleGithubSync = async (simulateOffline) => {
        const username = document.getElementById("githubUsernameInput").value.trim();
        try {
            const res = await api(`/api/students/${state.currentUserId}/github-sync`, {
                method: "POST",
                body: JSON.stringify({ github_username: username, simulate_offline: simulateOffline }),
            });
            await Promise.all([loadMetadata(), loadDashboard(), loadAnalytics()]);
            document.getElementById("studentSelect").value = state.currentUserId;
            showToast(res.warning || `Synced ${res.repos_scanned} repos (${res.evidence_saved} skill matches).`);
        } catch (err) {
            showToast(err.message);
        }
    };

    document.getElementById("syncGithubBtn").addEventListener("click", () => handleGithubSync(false));
    document.getElementById("simulateGithubBtn").addEventListener("click", () => handleGithubSync(true));

    document.getElementById("generateRoadmapBtn").addEventListener("click", async () => {
        await api(`/api/students/${state.currentUserId}/roadmap/generate`, { method: "POST" });
        await loadDashboard();
        showToast("6-Week roadmap generated from your current skill gaps.");
    });

    document.getElementById("runSqlBtn").addEventListener("click", runSqlQuery);
    document.getElementById("closeQuizBtn").addEventListener("click", () => {
        document.getElementById("quizModal").classList.add("hidden");
    });
    document.getElementById("submitQuizBtn").addEventListener("click", submitActiveQuiz);

    document.getElementById("openNewStudentBtn").addEventListener("click", () => {
        document.getElementById("studentModal").classList.remove("hidden");
    });
    document.getElementById("closeStudentModalBtn").addEventListener("click", () => {
        document.getElementById("studentModal").classList.add("hidden");
    });

    document.getElementById("newStudentForm").addEventListener("submit", async (e) => {
        e.preventDefault();
        try {
            const created = await api("/api/students", {
                method: "POST",
                body: JSON.stringify({
                    name: document.getElementById("newStudentName").value,
                    email: document.getElementById("newStudentEmail").value,
                    github_username: document.getElementById("newStudentGithub").value,
                    target_role_id: Number(document.getElementById("newStudentRole").value),
                }),
            });
            document.getElementById("studentModal").classList.add("hidden");
            e.target.reset();
            await loadMetadata();
            state.currentUserId = created.id;
            document.getElementById("studentSelect").value = created.id;
            await Promise.all([loadDashboard(), loadAnalytics()]);
            showToast("Student profile created.");
        } catch (err) {
            showToast(err.message);
        }
    });
}

document.addEventListener("DOMContentLoaded", init);
