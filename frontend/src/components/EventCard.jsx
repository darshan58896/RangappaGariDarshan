import { Calendar, MapPin, Pencil, PlusCircle, Ticket, Trash2, Users } from "lucide-react";
import { formatCurrency, formatDateTime, getCategoryStyle, isEventPast } from "../utils/formatters";

export function EventCard({ event, isAdmin, onBook, onEdit, onAddSeats, onDelete }) {
  const past = isEventPast(event.date_time);
  const soldOut = event.seats_available <= 0;
  const bookingDisabled = past || soldOut;

  let buttonLabel = "Book Tickets";
  if (past) buttonLabel = "Event Started";
  else if (soldOut) buttonLabel = "Sold Out";

  return (
    <article className="group flex flex-col justify-between rounded-2xl border border-slate-200 bg-white p-5 shadow-sm transition hover:-translate-y-0.5 hover:border-indigo-200 hover:shadow-md">
      <div>
        <div className="flex items-start justify-between gap-3">
          <span
            className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold capitalize ring-1 ring-inset ${getCategoryStyle(
              event.category
            )}`}
          >
            {event.category}
          </span>
          <span className="rounded-lg bg-slate-100 px-2.5 py-1 font-mono text-xs font-medium text-slate-600">
            {event.event_code}
          </span>
        </div>

        <h3 className="font-display mt-3.5 text-lg font-bold text-slate-900 group-hover:text-indigo-700">
          {event.name}
        </h3>

        <div className="mt-3 space-y-2 text-sm text-slate-600">
          <div className="flex items-center gap-2">
            <MapPin className="h-4 w-4 shrink-0 text-slate-400" />
            <span className="truncate">{event.venue}</span>
          </div>
          <div className="flex items-center gap-2">
            <Calendar className="h-4 w-4 shrink-0 text-slate-400" />
            <span>{formatDateTime(event.date_time)}</span>
          </div>
          <div className="flex items-center gap-2">
            <Users className="h-4 w-4 shrink-0 text-slate-400" />
            {soldOut ? (
              <span className="font-semibold text-rose-600">Sold out (0 seats left)</span>
            ) : event.seats_available <= 20 ? (
              <span className="font-semibold text-amber-600">
                Only {event.seats_available} seats left
              </span>
            ) : (
              <span>{event.seats_available} seats available</span>
            )}
          </div>
        </div>
      </div>

      <div className="mt-5 border-t border-slate-100 pt-4">
        <div className="flex items-center justify-between gap-3">
          <div>
            <p className="text-xs font-medium text-slate-500">Ticket Price</p>
            <p className="font-display text-xl font-extrabold text-slate-900">
              {formatCurrency(event.ticket_price)}
            </p>
          </div>

          <button
            type="button"
            disabled={bookingDisabled}
            onClick={() => onBook(event)}
            className={`inline-flex items-center gap-2 rounded-xl px-4 py-2.5 text-sm font-semibold transition ${
              bookingDisabled
                ? "cursor-not-allowed bg-slate-100 text-slate-400"
                : "bg-indigo-600 text-white shadow-sm shadow-indigo-200 hover:bg-indigo-700"
            }`}
          >
            <Ticket className="h-4 w-4" />
            {buttonLabel}
          </button>
        </div>

        {isAdmin && (
          <div className="mt-3 flex items-center justify-end gap-2 border-t border-dashed border-slate-200 pt-3">
            <button
              type="button"
              onClick={() => onAddSeats(event)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:border-emerald-300 hover:bg-emerald-50 hover:text-emerald-700"
            >
              <PlusCircle className="h-3.5 w-3.5" />
              Add Seats
            </button>
            <button
              type="button"
              onClick={() => onEdit(event)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:border-indigo-300 hover:bg-indigo-50 hover:text-indigo-700"
            >
              <Pencil className="h-3.5 w-3.5" />
              Edit
            </button>
            <button
              type="button"
              onClick={() => onDelete(event)}
              className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 transition hover:border-rose-300 hover:bg-rose-50 hover:text-rose-700"
            >
              <Trash2 className="h-3.5 w-3.5" />
              Delete
            </button>
          </div>
        )}
      </div>
    </article>
  );
}
