import { Calendar, MapPin, Ticket, XCircle } from "lucide-react";
import { formatCurrency, formatDateTime, isEventPast } from "../utils/formatters";

export function MyBookingsView({ bookings, loading, onCancelBooking, onBrowseEvents }) {
  if (loading) {
    return (
      <div className="grid gap-4 sm:grid-cols-2">
        {[1, 2].map((n) => (
          <div key={n} className="h-44 animate-pulse rounded-2xl bg-slate-200/70" />
        ))}
      </div>
    );
  }

  if (bookings.length === 0) {
    return (
      <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
        <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-indigo-50 text-indigo-600">
          <Ticket className="h-6 w-6" />
        </div>
        <h3 className="font-display mt-4 text-lg font-bold text-slate-900">No bookings yet</h3>
        <p className="mt-1 text-sm text-slate-500">
          Browse upcoming events and reserve your first seat.
        </p>
        <button
          type="button"
          onClick={onBrowseEvents}
          className="mt-5 inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white hover:bg-indigo-700"
        >
          Explore Upcoming Events
        </button>
      </div>
    );
  }

  return (
    <div className="space-y-4">
      {bookings.map((booking) => {
        const isCancelled = booking.status === "cancelled";
        const eventStarted = isEventPast(booking.event?.date_time);
        const canCancel = !isCancelled && !eventStarted;

        return (
          <div
            key={booking.id}
            className="flex flex-col justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm sm:flex-row sm:items-center"
          >
            <div className="space-y-2">
              <div className="flex flex-wrap items-center gap-2">
                <span
                  className={`inline-flex items-center rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ${
                    isCancelled
                      ? "bg-rose-50 text-rose-700 ring-1 ring-rose-200"
                      : "bg-emerald-50 text-emerald-700 ring-1 ring-emerald-200"
                  }`}
                >
                  {booking.status}
                </span>
                <span className="font-mono text-xs font-medium text-slate-500">
                  {booking.event?.event_code}
                </span>
                <span className="text-xs text-slate-400">
                  Booked {formatDateTime(booking.booked_at)}
                </span>
              </div>

              <h3 className="font-display text-lg font-bold text-slate-900">
                {booking.event?.name}
              </h3>

              <div className="flex flex-wrap gap-x-5 gap-y-1 text-sm text-slate-600">
                <span className="inline-flex items-center gap-1.5">
                  <MapPin className="h-4 w-4 text-slate-400" />
                  {booking.event?.venue}
                </span>
                <span className="inline-flex items-center gap-1.5">
                  <Calendar className="h-4 w-4 text-slate-400" />
                  {formatDateTime(booking.event?.date_time)}
                </span>
              </div>
            </div>

            <div className="flex flex-wrap items-center gap-4 border-t border-slate-100 pt-4 sm:border-t-0 sm:pt-0">
              <div className="text-left sm:text-right">
                <p className="text-xs font-medium text-slate-500">
                  {booking.tickets} {booking.tickets === 1 ? "ticket" : "tickets"}
                </p>
                <p className="font-display text-xl font-extrabold text-slate-900">
                  {formatCurrency(booking.total_price)}
                </p>
              </div>

              {canCancel ? (
                <button
                  type="button"
                  onClick={() => onCancelBooking(booking.id)}
                  className="inline-flex items-center gap-1.5 rounded-xl border border-rose-200 bg-rose-50 px-4 py-2.5 text-sm font-semibold text-rose-700 transition hover:bg-rose-100"
                >
                  <XCircle className="h-4 w-4" />
                  Cancel
                </button>
              ) : (
                <span className="rounded-xl bg-slate-100 px-3.5 py-2 text-xs font-medium text-slate-500">
                  {isCancelled ? "Cancelled" : "Event Started"}
                </span>
              )}
            </div>
          </div>
        );
      })}
    </div>
  );
}
