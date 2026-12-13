import { useState } from "react";
import { X } from "lucide-react";
import { toLocalDateTimeInputValue } from "../utils/formatters";

const CATEGORIES = ["concert", "conference", "sports", "theatre"];

export function EventFormModal({ initialEvent, onClose, onSave }) {
  const isEditing = Boolean(initialEvent);

  const [form, setForm] = useState({
    event_code: initialEvent?.event_code || "",
    name: initialEvent?.name || "",
    venue: initialEvent?.venue || "",
    category: initialEvent?.category || "concert",
    date_time: initialEvent ? toLocalDateTimeInputValue(initialEvent.date_time) : "",
    ticket_price: initialEvent ? String(initialEvent.ticket_price) : "50",
    seats_available: initialEvent ? String(initialEvent.seats_available) : "100",
  });
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  const handleChange = (field) => (e) => {
    setForm((prev) => ({ ...prev, [field]: e.target.value }));
  };

  const handleSubmit = async (e) => {
    e.preventDefault();
    setError("");
    setSubmitting(true);
    try {
      const payload = {
        event_code: form.event_code.trim(),
        name: form.name.trim(),
        venue: form.venue.trim(),
        category: form.category.trim(),
        date_time: new Date(form.date_time).toISOString(),
        ticket_price: Number(form.ticket_price),
        seats_available: Number.parseInt(form.seats_available, 10),
      };
      await onSave(payload, initialEvent?.id);
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm">
      <div className="w-full max-w-lg rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <div className="flex items-center justify-between">
          <h3 className="font-display text-xl font-bold text-slate-900">
            {isEditing ? "Update Event" : "Create New Event"}
          </h3>
          <button
            type="button"
            onClick={onClose}
            className="rounded-lg p-1.5 text-slate-400 hover:bg-slate-100 hover:text-slate-700"
          >
            <X className="h-5 w-5" />
          </button>
        </div>

        {error && (
          <div className="mt-4 rounded-xl border border-rose-200 bg-rose-50 px-3.5 py-2.5 text-sm text-rose-700">
            {error}
          </div>
        )}

        <form onSubmit={handleSubmit} className="mt-5 space-y-4">
          <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
            <div>
              <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Event Code
              </label>
              <input
                type="text"
                required
                value={form.event_code}
                onChange={handleChange("event_code")}
                placeholder="EVT-2026-01"
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm uppercase outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <div>
              <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Category
              </label>
              <select
                value={form.category}
                onChange={handleChange("category")}
                className="w-full rounded-xl border border-slate-200 bg-white px-3 py-2 text-sm capitalize outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              >
                {CATEGORIES.map((cat) => (
                  <option key={cat} value={cat} className="capitalize">
                    {cat}
                  </option>
                ))}
              </select>
            </div>
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
              Event Name
            </label>
            <input
              type="text"
              required
              value={form.name}
              onChange={handleChange("name")}
              placeholder="Summer Symphony Night"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          <div>
            <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
              Venue
            </label>
            <input
              type="text"
              required
              value={form.venue}
              onChange={handleChange("venue")}
              placeholder="Grand Civic Hall"
              className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
            />
          </div>

          <div className="grid grid-cols-1 gap-4 sm:grid-cols-3">
            <div className="sm:col-span-1">
              <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Ticket Price ($)
              </label>
              <input
                type="number"
                required
                min="0"
                step="0.01"
                value={form.ticket_price}
                onChange={handleChange("ticket_price")}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <div className="sm:col-span-1">
              <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Seats Available
              </label>
              <input
                type="number"
                required
                min="0"
                step="1"
                value={form.seats_available}
                onChange={handleChange("seats_available")}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>

            <div className="sm:col-span-1">
              <label className="mb-1 block text-xs font-semibold uppercase tracking-wide text-slate-600">
                Date & Time
              </label>
              <input
                type="datetime-local"
                required
                value={form.date_time}
                onChange={handleChange("date_time")}
                className="w-full rounded-xl border border-slate-200 px-3 py-2 text-sm outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
            </div>
          </div>

          <div className="flex items-center justify-end gap-3 pt-2">
            <button
              type="button"
              onClick={onClose}
              className="rounded-xl border border-slate-200 px-4 py-2.5 text-sm font-medium text-slate-700 hover:bg-slate-50"
            >
              Cancel
            </button>
            <button
              type="submit"
              disabled={submitting}
              className="rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
            >
              {submitting ? "Saving..." : isEditing ? "Save Changes" : "Create Event"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
