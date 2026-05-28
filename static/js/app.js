(function () {
    const THEME_KEY = "tripwave_theme";
    const SIDEBAR_KEY = "tripwave_sidebar_collapsed";

    const root = document.documentElement;

    function applyTheme(t) {
        root.setAttribute("data-theme", t);
        const icon = document.getElementById("themeIcon");
        if (icon) {
            icon.className = t === "dark" ? "fa-solid fa-sun" : "fa-solid fa-moon";
        }
    }

    function applySidebar(collapsed) {
        const sidebar = document.getElementById("appSidebar");
        const main = document.getElementById("appMain");
        if (!sidebar || !main) return;
        if (collapsed) {
            sidebar.classList.add("collapsed");
            main.classList.add("sidebar-collapsed");
        } else {
            sidebar.classList.remove("collapsed");
            main.classList.remove("sidebar-collapsed");
        }
    }

    const savedTheme = localStorage.getItem(THEME_KEY) || "light";
    applyTheme(savedTheme);

    document.addEventListener("DOMContentLoaded", function () {
        applyTheme(localStorage.getItem(THEME_KEY) || "light");

        const collapsed = localStorage.getItem(SIDEBAR_KEY) === "1";
        applySidebar(collapsed);

        const themeBtn = document.getElementById("themeToggle");
        if (themeBtn) {
            themeBtn.addEventListener("click", function () {
                const next = root.getAttribute("data-theme") === "dark" ? "light" : "dark";
                localStorage.setItem(THEME_KEY, next);
                applyTheme(next);
            });
        }

        const sideBtn = document.getElementById("sidebarToggle");
        const backdrop = document.getElementById("sidebarBackdrop");

        function closeMobileSidebar() {
            const sidebar = document.getElementById("appSidebar");
            if (sidebar) sidebar.classList.remove("mobile-open");
            if (backdrop) backdrop.classList.remove("visible");
        }

        if (sideBtn) {
            sideBtn.addEventListener("click", function () {
                const sidebar = document.getElementById("appSidebar");
                if (window.innerWidth <= 768) {
                    const open = !sidebar.classList.contains("mobile-open");
                    sidebar.classList.toggle("mobile-open", open);
                    if (backdrop) backdrop.classList.toggle("visible", open);
                    return;
                }
                const now = !sidebar.classList.contains("collapsed");
                localStorage.setItem(SIDEBAR_KEY, now ? "1" : "0");
                applySidebar(now);
            });
        }

        if (backdrop) {
            backdrop.addEventListener("click", closeMobileSidebar);
        }

        document.addEventListener("keydown", function (e) {
            if (e.key === "Escape") closeMobileSidebar();
        });

        window.addEventListener("resize", function () {
            if (window.innerWidth > 768) closeMobileSidebar();
        });

        const path = window.location.pathname;
        document.querySelectorAll(".app-sidebar a.side-link").forEach(function (a) {
            if (a.getAttribute("data-path") === path) a.classList.add("active");
        });
    });
})();
