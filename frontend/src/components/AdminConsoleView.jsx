import { Pencil, Plus, PlusCircle, Trash2 } from "lucide-react";
import { formatCurrency, formatDateTime, getCategoryStyle, isEventPast } from "../utils/formatters";

export function AdminConsoleView({
  events,
  includePast,
  onToggleIncludePast,
  onCreateEvent,
  onEditEvent,
  onAddSeats,
  onDeleteEvent,
}) {
  return (
    <div className="space-y-5">
      <div className="flex flex-wrap items-center justify-between gap-4 rounded-2xl border border-slate-200 bg-white p-5 shadow-sm">
        <div>
          <h2 className="font-display text-xl font-bold text-slate-900">
            Event Inventory Management
          </h2>
          <p className="mt-0.5 text-sm text-slate-500">
            Create new events, edit details, release extra seats, or remove cancelled events.
          </p>
        </div>

        <div className="flex flex-wrap items-center gap-3">
          <label className="inline-flex cursor-pointer items-center gap-2 rounded-xl border border-slate-200 bg-slate-50 px-3 py-2 text-xs font-medium text-slate-700">
            <input
              type="checkbox"
              checked={includePast}
              onChange={(e) => onToggleIncludePast(e.target.checked)}
              className="h-4 w-4 rounded border-slate-300 text-indigo-600 focus:ring-indigo-500"
            />
            Show Past Events
          </label>

          <button
            type="button"
            onClick={onCreateEvent}
            className="inline-flex items-center gap-2 rounded-xl bg-indigo-600 px-4 py-2.5 text-sm font-semibold text-white shadow-sm hover:bg-indigo-700"
          >
            <Plus className="h-4 w-4" />
            Add Event
          </button>
        </div>
      </div>

      <div className="overflow-hidden rounded-2xl border border-slate-200 bg-white shadow-sm">
        <div className="overflow-x-auto">
          <table className="min-w-full divide-y divide-slate-200 text-left text-sm">
            <thead className="bg-slate-50 text-xs font-semibold uppercase tracking-wider text-slate-500">
              <tr>
                <th className="px-5 py-3.5">Code</th>
                <th className="px-5 py-3.5">Event</th>
                <th className="px-5 py-3.5">Category</th>
                <th className="px-5 py-3.5">Date & Time</th>
                <th className="px-5 py-3.5">Price</th>
                <th className="px-5 py-3.5">Seats</th>
                <th className="px-5 py-3.5 text-right">Actions</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-100">
              {events.length === 0 ? (
                <tr>
                  <td colSpan={7} className="px-5 py-10 text-center text-slate-500">
                    No events found. Click &ldquo;Add Event&rdquo; to publish one.
                  </td>
                </tr>
              ) : (
                events.map((event) => {
                  const past = isEventPast(event.date_time);
                  return (
                    <tr key={event.id} className="hover:bg-slate-50/70">
                      <td className="whitespace-nowrap px-5 py-4 font-mono text-xs font-semibold text-slate-700">
                        {event.event_code}
                      </td>
                      <td className="px-5 py-4">
                        <p className="font-semibold text-slate-900">{event.name}</p>
                        <p className="text-xs text-slate-500">{event.venue}</p>
                      </td>
                      <td className="whitespace-nowrap px-5 py-4">
                        <span
                          className={`inline-flex rounded-full px-2.5 py-0.5 text-xs font-semibold capitalize ring-1 ring-inset ${getCategoryStyle(
                            event.category
                          )}`}
                        >
                          {event.category}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-5 py-4 text-slate-600">
                        <span>{formatDateTime(event.date_time)}</span>
                        {past && (
                          <span className="ml-2 rounded bg-slate-200 px-1.5 py-0.5 text-[10px] font-semibold uppercase text-slate-600">
                            Past
                          </span>
                        )}
                      </td>
                      <td className="whitespace-nowrap px-5 py-4 font-semibold text-slate-900">
                        {formatCurrency(event.ticket_price)}
                      </td>
                      <td className="whitespace-nowrap px-5 py-4">
                        <span
                          className={`font-semibold ${
                            event.seats_available === 0 ? "text-rose-600" : "text-slate-800"
                          }`}
                        >
                          {event.seats_available}
                        </span>
                      </td>
                      <td className="whitespace-nowrap px-5 py-4 text-right">
                        <div className="inline-flex items-center gap-1.5">
                          <button
                            type="button"
                            onClick={() => onAddSeats(event)}
                            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-emerald-300 hover:bg-emerald-50 hover:text-emerald-700"
                          >
                            <PlusCircle className="h-3.5 w-3.5" />
                            Seats
                          </button>
                          <button
                            type="button"
                            onClick={() => onEditEvent(event)}
                            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-indigo-300 hover:bg-indigo-50 hover:text-indigo-700"
                          >
                            <Pencil className="h-3.5 w-3.5" />
                            Edit
                          </button>
                          <button
                            type="button"
                            onClick={() => onDeleteEvent(event)}
                            className="inline-flex items-center gap-1 rounded-lg border border-slate-200 px-2.5 py-1.5 text-xs font-medium text-slate-700 hover:border-rose-300 hover:bg-rose-50 hover:text-rose-700"
                          >
                            <Trash2 className="h-3.5 w-3.5" />
                            Delete
                          </button>
                        </div>
                      </td>
                    </tr>
                  );
                })
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
}
