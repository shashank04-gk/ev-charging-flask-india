document.addEventListener('DOMContentLoaded', () => {
  // 1. Station Finder: Auto-submit filter dropdowns while preserving URL query params
  const filterForm = document.getElementById('station-filter-form');
  if (filterForm) {
    const autoSelects = filterForm.querySelectorAll('select[data-auto-submit="true"]');
    autoSelects.forEach((select) => {
      select.addEventListener('change', () => {
        filterForm.submit();
      });
    });
  }

  // 2. Station Detail: Interactive hourly slot tiles + live capacity preview
  const slotContainer = document.getElementById('hourly-slots-grid');
  const startSelect = document.getElementById('start_time');
  const durationSelect = document.getElementById('duration_minutes');
  const dateInput = document.getElementById('booking_date');
  const availabilityDateInput = document.getElementById('availability-date-picker');
  const liveBanner = document.getElementById('live-slot-banner');

  if (availabilityDateInput) {
    availabilityDateInput.addEventListener('change', () => {
      const url = new URL(window.location.href);
      url.searchParams.set('date', availabilityDateInput.value);
      window.location.href = url.toString();
    });
  }

  async function refreshSlotPreview() {
    if (!liveBanner || !startSelect || !durationSelect || !dateInput) return;
    const stationId = liveBanner.dataset.stationId;
    if (!stationId) return;

    const params = new URLSearchParams({
      date: dateInput.value,
      start_time: startSelect.value,
      duration: durationSelect.value
    });

    try {
      const res = await fetch(`/api/stations/${stationId}/slot-check?${params.toString()}`);
      const data = await res.json();
      if (!data.valid) {
        liveBanner.className = 'alert alert-danger py-2 px-3 small mb-3';
        liveBanner.textContent = data.message;
        return;
      }
      if (data.is_full) {
        liveBanner.className = 'alert alert-warning py-2 px-3 small mb-3';
        liveBanner.innerHTML = `<strong>${data.start_time}–${data.end_time} on ${data.date}:</strong> All ${data.total_chargers} charger(s) are already booked for this window.`;
      } else {
        liveBanner.className = 'alert alert-success py-2 px-3 small mb-3';
        liveBanner.innerHTML = `<strong>${data.start_time}–${data.end_time} on ${data.date}:</strong> ${data.free_chargers} of ${data.total_chargers} charger(s) available.`;
      }
    } catch {
      // Ignore network transient errors
    }
  }

  if (slotContainer && startSelect) {
    const tiles = slotContainer.querySelectorAll('.slot-tile');
    const syncSelectedTile = () => {
      tiles.forEach((tile) => {
        tile.classList.toggle('selected', tile.dataset.startTime === startSelect.value);
      });
    };

    tiles.forEach((tile) => {
      tile.addEventListener('click', () => {
        startSelect.value = tile.dataset.startTime;
        syncSelectedTile();
        refreshSlotPreview();
      });
    });

    startSelect.addEventListener('change', () => {
      syncSelectedTile();
      refreshSlotPreview();
    });
    if (durationSelect) durationSelect.addEventListener('change', refreshSlotPreview);
    if (dateInput) dateInput.addEventListener('change', refreshSlotPreview);

    syncSelectedTile();
    refreshSlotPreview();
  }

  // 3. Operator Portal: Populate Bootstrap modal with booking details & target action
  const decisionModal = document.getElementById('operatorDecisionModal');
  if (decisionModal) {
    decisionModal.addEventListener('show.bs.modal', (event) => {
      const button = event.relatedTarget;
      if (!button) return;

      const form = document.getElementById('operator-decision-form');
      const title = document.getElementById('decisionModalLabel');
      const summary = document.getElementById('decisionModalSummary');
      const actionInput = form.querySelector('input[name="action"]');
      const noteInput = form.querySelector('textarea[name="operator_note"]');
      const confirmBtn = document.getElementById('decisionConfirmBtn');

      const action = button.dataset.action;
      const refCode = button.dataset.refCode;
      const driver = button.dataset.driver;
      const station = button.dataset.station;
      const slot = button.dataset.slot;
      const existingNote = button.dataset.note || '';

      form.action = button.dataset.postUrl;
      actionInput.value = action;
      noteInput.value = existingNote;

      if (action === 'APPROVED') {
        title.textContent = `Approve Booking ${refCode}`;
        confirmBtn.className = 'btn btn-emerald';
        confirmBtn.textContent = 'Confirm Approval';
      } else {
        title.textContent = `Reject Booking ${refCode}`;
        confirmBtn.className = 'btn btn-danger';
        confirmBtn.textContent = 'Confirm Rejection';
      }

      summary.textContent = `${driver} at ${station} (${slot})`;
    });
  }

  // 4. Login Page: Quick-fill demo credentials
  document.querySelectorAll('[data-demo-email]').forEach((btn) => {
    btn.addEventListener('click', () => {
      const emailField = document.getElementById('email');
      const passwordField = document.getElementById('password');
      if (emailField && passwordField) {
        emailField.value = btn.dataset.demoEmail;
        passwordField.value = btn.dataset.demoPassword;
      }
    });
  });
});
