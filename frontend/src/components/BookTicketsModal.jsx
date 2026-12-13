import { useState } from "react";
import { Minus, Plus, Ticket, X } from "lucide-react";
import { formatCurrency, formatDateTime } from "../utils/formatters";

export function BookTicketsModal({ event, onClose, onConfirm }) {
  const [tickets, setTickets] = useState(1);
  const [submitting, setSubmitting] = useState(false);
  const [error, setError] = useState("");

  if (!event) return null;

  const maxSeats = event.seats_available;
  const totalPrice = Number(event.ticket_price) * (Number(tickets) || 0);

  const handleSubmit = async (e) => {
    e.preventDefault();
    const parsed = Number(tickets);
    if (!Number.isInteger(parsed) || parsed < 1 || parsed > maxSeats) {
      setError(`Please select a whole number between 1 and ${maxSeats}.`);
      return;
    }
    setError("");
    setSubmitting(true);
    try {
      await onConfirm(event.id, parsed);
    } catch (err) {
      setError(err.message);
      setSubmitting(false);
    }
  };

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-slate-900/60 p-4 backdrop-blur-sm">
      <div className="w-full max-w-md rounded-2xl border border-slate-200 bg-white p-6 shadow-2xl">
        <div className="flex items-start justify-between gap-4">
          <div>
            <span className="font-mono text-xs font-semibold uppercase tracking-wider text-indigo-600">
              {event.event_code}
            </span>
            <h3 className="font-display mt-1 text-xl font-bold text-slate-900">{event.name}</h3>
            <p className="mt-1 text-xs text-slate-500">
              {event.venue} &bull; {formatDateTime(event.date_time)}
            </p>
          </div>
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

        <form onSubmit={handleSubmit} className="mt-5 space-y-5">
          <div>
            <div className="flex items-center justify-between text-sm">
              <label className="font-medium text-slate-700">Number of Tickets</label>
              <span className="text-xs text-slate-500">{maxSeats} seats available</span>
            </div>

            <div className="mt-2 flex items-center gap-3">
              <button
                type="button"
                onClick={() => setTickets((prev) => Math.max(1, Number(prev) - 1))}
                className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-50"
                aria-label="Decrease tickets"
              >
                <Minus className="h-4 w-4" />
              </button>
              <input
                type="number"
                min={1}
                max={maxSeats}
                step={1}
                value={tickets}
                onChange={(e) => setTickets(e.target.value)}
                className="h-10 flex-1 rounded-xl border border-slate-200 text-center text-base font-semibold text-slate-900 outline-none focus:border-indigo-500 focus:ring-2 focus:ring-indigo-100"
              />
              <button
                type="button"
                onClick={() => setTickets((prev) => Math.min(maxSeats, Number(prev) + 1))}
                className="flex h-10 w-10 items-center justify-center rounded-xl border border-slate-200 text-slate-700 hover:bg-slate-50"
                aria-label="Increase tickets"
              >
                <Plus className="h-4 w-4" />
              </button>
            </div>
          </div>

          <div className="rounded-xl bg-slate-50 p-4">
            <div className="flex items-center justify-between text-sm text-slate-600">
              <span>Price per ticket</span>
              <span>{formatCurrency(event.ticket_price)}</span>
            </div>
            <div className="mt-2 flex items-center justify-between border-t border-slate-200 pt-2 text-base font-bold text-slate-900">
              <span>Total</span>
              <span className="text-indigo-700">{formatCurrency(totalPrice)}</span>
            </div>
          </div>

          <div className="flex items-center justify-end gap-3">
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
              className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-5 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700 disabled:opacity-60"
            >
              <Ticket className="h-4 w-4" />
              {submitting ? "Booking..." : "Confirm Booking"}
            </button>
          </div>
        </form>
      </div>
    </div>
  );
}
