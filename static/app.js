// Client-side JavaScript: (1) form validation before submit, (2) fetch() to our own Flask route.
// No external services are called from here.
document.addEventListener("DOMContentLoaded", () => {
  const token = document.querySelector('meta[name="csrf-token"]').content;

  // ---- 1. Client-side validation (server still re-validates everything) ----
  const form = document.getElementById("invoice-form");
  if (form) {
    form.addEventListener("submit", (e) => {
      const f = form.elements;
      const errors = {};
      if (!f.client_name.value.trim()) errors.client_name = "Client name is required.";
      if (f.client_email.value && !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(f.client_email.value))
        errors.client_email = "Enter a valid email address or leave it blank.";
      if (!f.invoice_number.value.trim()) errors.invoice_number = "Invoice number is required.";
      const amount = parseFloat(f.amount.value);
      if (!(amount > 0 && amount <= 1000000)) errors.amount = "Amount must be greater than 0.";
      if (!f.due_date.value) errors.due_date = "Pick a due date.";

      form.querySelectorAll(".field-error").forEach((el) => {
        el.textContent = errors[el.dataset.for] || "";
      });
      if (Object.keys(errors).length) {
        e.preventDefault();
        form.querySelector(".field-error:not(:empty)").scrollIntoView({ block: "center" });
      }
    });
  }

  // ---- 2. Draft reminder: browser -> Flask route -> AI -> back to the dialog ----
  const dlg = document.getElementById("reminder-dialog");
  if (!dlg) return;
  const text = document.getElementById("dlg-text");
  const status = document.getElementById("dlg-status");

  document.querySelectorAll(".reminder-btn").forEach((btn) => {
    btn.addEventListener("click", async () => {
      document.getElementById("dlg-title").textContent = "Reminder for " + btn.dataset.client;
      text.value = "";
      status.textContent = "Drafting with AI…";
      dlg.showModal();
      try {
        const resp = await fetch(`/invoices/${btn.dataset.id}/reminder`, {
          method: "POST",
          headers: { "X-CSRF-Token": token },
        });
        const data = await resp.json();
        if (!resp.ok) throw new Error(data.error || "Something went wrong.");
        text.value = data.reminder;
        status.textContent = "Tone: " + data.tone + ". Review and edit before sending.";
      } catch (err) {
        status.textContent = err.message;
      }
    });
  });

  document.getElementById("dlg-close").addEventListener("click", () => {
    dlg.close();
    location.reload(); // refresh the reminder counter
  });
  document.getElementById("dlg-copy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(text.value);
      status.textContent = "Copied to clipboard.";
    } catch {
      text.select();
      status.textContent = "Press Ctrl+C / Cmd+C to copy.";
    }
  });
});
