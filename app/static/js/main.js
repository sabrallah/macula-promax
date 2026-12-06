/* ==========================================================================
   MACULA // INTERACTIVE CLINICAL OPTICS ENGINE
   ========================================================================== */

document.addEventListener('DOMContentLoaded', () => {
    initThemeToggle();
    initBootstrapHelpers();
    initPointerOptics();
    initPasswordToggles();
    initClientsDirectory();
    initMeasurementStudio();
    initModalProtractors();
});

/* --------------------------------------------------------------------------
   1. Theme Toggle with View Transitions API
   -------------------------------------------------------------------------- */
function initThemeToggle() {
    const toggleBtn = document.getElementById('themeToggle');
    const iconEl = document.getElementById('themeToggleIcon');
    if (!toggleBtn) return;

    const getEffectiveTheme = () => {
        const stored = localStorage.getItem('macula-theme');
        if (stored === 'light' || stored === 'dark') return stored;
        return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';
    };

    const applyTheme = (theme) => {
        document.documentElement.dataset.theme = theme;
        if (iconEl) {
            iconEl.className = theme === 'dark' ? 'bi bi-sun-fill' : 'bi bi-moon-stars-fill';
        }
        toggleBtn.setAttribute('aria-label', theme === 'dark' ? 'Switch to Daylight Atelier' : 'Switch to Darkroom Exam Mode');
        toggleBtn.setAttribute('title', theme === 'dark' ? 'Daylight Atelier' : 'Darkroom Exam Mode');
    };

    applyTheme(getEffectiveTheme());

    toggleBtn.addEventListener('click', () => {
        const next = getEffectiveTheme() === 'dark' ? 'light' : 'dark';
        const commit = () => {
            localStorage.setItem('macula-theme', next);
            applyTheme(next);
        };

        if (document.startViewTransition && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
            document.startViewTransition(commit);
        } else {
            commit();
        }
    });
}

/* --------------------------------------------------------------------------
   2. Bootstrap Tooltips & Auto-dismiss Alerts
   -------------------------------------------------------------------------- */
function initBootstrapHelpers() {
    if (window.bootstrap) {
        document.querySelectorAll('[data-bs-toggle="tooltip"]').forEach((el) => {
            new bootstrap.Tooltip(el);
        });

        document.querySelectorAll('.macula-alert[data-autohide="true"]').forEach((alertEl) => {
            setTimeout(() => {
                bootstrap.Alert.getOrCreateInstance(alertEl).close();
            }, 5000);
        });
    }
}

/* --------------------------------------------------------------------------
   3. Pointer-driven Optical Lens Refraction (Auth Showcase)
   -------------------------------------------------------------------------- */
function initPointerOptics() {
    const showcase = document.querySelector('.auth-showcase');
    if (!showcase) return;

    showcase.addEventListener('pointermove', (e) => {
        const rect = showcase.getBoundingClientRect();
        const x = ((e.clientX - rect.left) / rect.width) * 100;
        const y = ((e.clientY - rect.top) / rect.height) * 100;
        showcase.style.setProperty('--mx', x.toFixed(1));
        showcase.style.setProperty('--my', y.toFixed(1));
    });
}

/* --------------------------------------------------------------------------
   4. Password Visibility Toggle
   -------------------------------------------------------------------------- */
function initPasswordToggles() {
    document.querySelectorAll('[data-toggle-password]').forEach((btn) => {
        btn.addEventListener('click', () => {
            const targetId = btn.getAttribute('data-toggle-password');
            const input = document.getElementById(targetId);
            if (!input) return;
            const show = input.type === 'password';
            input.type = show ? 'text' : 'password';
            const icon = btn.querySelector('i');
            if (icon) {
                icon.className = show ? 'bi bi-eye-slash' : 'bi bi-eye';
            }
        });
    });
}

/* --------------------------------------------------------------------------
   5. Clients Directory Live Search & Segment Filtering
   -------------------------------------------------------------------------- */
function initClientsDirectory() {
    const searchInput = document.getElementById('clientSearchInput');
    const rows = Array.from(document.querySelectorAll('[data-client-row]'));
    if (!searchInput || rows.length === 0) return;

    const filterButtons = Array.from(document.querySelectorAll('[data-client-filter]'));
    const countBadge = document.getElementById('clientsVisibleCount');
    const emptyNotice = document.getElementById('clientsEmptyFilter');
    let activeFilter = 'all';

    const applyFilters = () => {
        const query = searchInput.value.trim().toLowerCase();
        let visible = 0;

        rows.forEach((row) => {
            const searchHaystack = (row.dataset.search || '').toLowerCase();
            const gender = (row.dataset.gender || '').toLowerCase();
            const hasSocial = row.dataset.social === 'true';

            const matchesQuery = !query || searchHaystack.includes(query);
            const matchesFilter =
                activeFilter === 'all' ||
                (activeFilter === 'social' && hasSocial) ||
                gender === activeFilter;

            const show = matchesQuery && matchesFilter;
            row.hidden = !show;
            if (show) visible += 1;
        });

        if (countBadge) {
            countBadge.textContent = `${visible} / ${rows.length}`;
        }
        if (emptyNotice) {
            emptyNotice.hidden = visible > 0;
        }
    };

    searchInput.addEventListener('input', applyFilters);

    filterButtons.forEach((btn) => {
        btn.addEventListener('click', () => {
            activeFilter = btn.dataset.clientFilter || 'all';
            filterButtons.forEach((b) => b.classList.toggle('is-active', b === btn));
            if (document.startViewTransition && !window.matchMedia('(prefers-reduced-motion: reduce)').matches) {
                document.startViewTransition(applyFilters);
            } else {
                applyFilters();
            }
        });
    });

    // Keyboard shortcut `/` focuses search cleanly
    document.addEventListener('keydown', (e) => {
        const active = document.activeElement;
        const isTyping = active && (active.isContentEditable || ['INPUT', 'TEXTAREA', 'SELECT'].includes(active.tagName));
        if (e.key === '/' && active !== searchInput && !isTyping) {
            e.preventDefault();
            searchInput.focus();
        }
    });
}

/* --------------------------------------------------------------------------
   6. Measurement Studio: Live Dual-Eye Protractor, Coating Preview & Billing
   -------------------------------------------------------------------------- */
function initMeasurementStudio() {
    const form = document.getElementById('measurementForm');
    if (!form) return;

    // Billing calculator + live payment completion bar
    const totalInput = document.getElementById('totalAmount');
    const advanceInput = document.getElementById('advanceAmount');
    const remainingInput = document.getElementById('remainingAmount');
    const billingBar = document.getElementById('billingProgressFill');
    const billingPercent = document.getElementById('billingProgressLabel');

    const updateBilling = () => {
        if (!totalInput || !advanceInput || !remainingInput) return;
        const total = parseFloat(totalInput.value) || 0;
        const advance = parseFloat(advanceInput.value) || 0;
        const remaining = Math.max(0, total - advance);
        remainingInput.value = remaining.toFixed(2);

        const pct = total > 0 ? Math.min(100, Math.max(0, (advance / total) * 100)) : 0;
        if (billingBar) billingBar.style.width = `${pct.toFixed(0)}%`;
        if (billingPercent) billingPercent.textContent = `${pct.toFixed(0)}% collected`;
    };

    if (totalInput && advanceInput) {
        totalInput.addEventListener('input', updateBilling);
        advanceInput.addEventListener('input', updateBilling);
        updateBilling();
    }

    // Live Eye Protractors (OD = right, OS = left)
    const eyes = ['right', 'left'];

    const formatDiopter = (val) => {
        const num = parseFloat(val);
        if (Number.isNaN(num)) return '0.00';
        return (num > 0 ? '+' : '') + num.toFixed(2);
    };

    const syncEyeVisualizer = (eye) => {
        const sph = document.getElementById(`${eye}_eye_sph`)?.value;
        const cyl = document.getElementById(`${eye}_eye_cyl`)?.value;
        const axisEl = document.getElementById(`${eye}_eye_axis`);
        const add = document.getElementById(`${eye}_eye_add`)?.value;

        let axisVal = parseInt(axisEl?.value ?? '90', 10);
        if (Number.isNaN(axisVal)) axisVal = 90;
        axisVal = Math.max(0, Math.min(180, axisVal));

        const needle = document.getElementById(`${eye}AxisNeedle`);
        if (needle) {
            // Optical axis 0° is horizontal right-to-left, 90° is vertical, 180° is horizontal
            needle.style.transform = `rotate(${-axisVal}deg)`;
        }

        const axisLabel = document.getElementById(`${eye}AxisReadout`);
        if (axisLabel) {
            axisLabel.textContent = `${axisVal}°`;
        }

        const rxReadout = document.getElementById(`${eye}RxSummary`);
        if (rxReadout) {
            const parts = [
                `SPH ${formatDiopter(sph)}`,
                `CYL ${formatDiopter(cyl)}`,
                `× ${axisVal}°`
            ];
            if (add !== '' && add !== undefined && !Number.isNaN(parseFloat(add))) {
                parts.push(`ADD ${formatDiopter(add)}`);
            }
            rxReadout.textContent = parts.join(' · ');
        }
    };

    eyes.forEach((eye) => {
        ['sph', 'cyl', 'axis', 'add'].forEach((metric) => {
            const el = document.getElementById(`${eye}_eye_${metric}`);
            if (el) {
                el.addEventListener('input', () => syncEyeVisualizer(eye));
            }
        });

        // Interactive click/drag directly on SVG protractor to set AXIS (0-180°)
        const svg = document.getElementById(`${eye}ProtractorSvg`);
        const axisInput = document.getElementById(`${eye}_eye_axis`);
        if (svg && axisInput) {
            let dragging = false;

            const setAxisFromPointer = (e) => {
                const rect = svg.getBoundingClientRect();
                const cx = rect.left + rect.width / 2;
                const cy = rect.top + rect.height / 2;
                const dx = e.clientX - cx;
                const dy = cy - e.clientY; // invert Y so upper semicircle is positive
                let angle = Math.round((Math.atan2(dy, dx) * 180) / Math.PI);
                if (angle < 0) angle += 180;
                angle = Math.max(0, Math.min(180, angle));
                axisInput.value = angle;
                syncEyeVisualizer(eye);
            };

            svg.addEventListener('pointerdown', (e) => {
                dragging = true;
                svg.setPointerCapture(e.pointerId);
                setAxisFromPointer(e);
            });
            svg.addEventListener('pointermove', (e) => {
                if (dragging) setAxisFromPointer(e);
            });
            svg.addEventListener('pointerup', () => { dragging = false; });
            svg.addEventListener('pointercancel', () => { dragging = false; });
        }

        syncEyeVisualizer(eye);
    });

    // Live Lens Coating Visual Simulation from selected Treatments
    const treatmentCheckboxes = Array.from(form.querySelectorAll('input[name="treatments"]'));
    const lensDiscs = Array.from(document.querySelectorAll('.lens-glass-disc'));
    const activeCoatingsBadge = document.getElementById('activeCoatingsBadge');

    const updateCoatingsPreview = () => {
        const selected = treatmentCheckboxes.filter((cb) => cb.checked).map((cb) => cb.value);

        let fill = 'url(#lensGradientDefault)';
        if (selected.includes('anti_blue_light')) fill = 'url(#lensGradientBlueLight)';
        if (selected.includes('anti_reflexion')) fill = 'url(#lensGradientAR)';
        if (selected.includes('transitions')) fill = 'url(#lensGradientTransitions)';
        if (selected.includes('polarized')) fill = 'url(#lensGradientPolarized)';
        if (selected.includes('mirrored')) fill = 'url(#lensGradientMirrored)';

        lensDiscs.forEach((disc) => {
            disc.setAttribute('fill', fill);
        });

        if (activeCoatingsBadge) {
            activeCoatingsBadge.textContent = selected.length > 0
                ? `${selected.length} coating${selected.length > 1 ? 's' : ''} active`
                : 'Clear optical lens';
        }
    };

    treatmentCheckboxes.forEach((cb) => {
        cb.addEventListener('change', updateCoatingsPreview);
    });
    updateCoatingsPreview();
}

/* --------------------------------------------------------------------------
   7. Modal Mini-Protractors on Client Dossier View
   -------------------------------------------------------------------------- */
function initModalProtractors() {
    document.querySelectorAll('[data-modal-axis]').forEach((needle) => {
        const deg = parseInt(needle.dataset.modalAxis || '90', 10);
        if (!Number.isNaN(deg)) {
            needle.style.transform = `rotate(${-Math.max(0, Math.min(180, deg))}deg)`;
        }
    });
}
