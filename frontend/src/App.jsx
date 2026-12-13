import { useCallback, useEffect, useState } from "react";
import { CalendarDays, Plus, Sparkles, Ticket } from "lucide-react";
import {
  authApi,
  bookingsApi,
  clearAuthSession,
  eventsApi,
  getStoredToken,
  getStoredUser,
  saveAuthSession,
} from "./api/client";
import { AddSeatsModal } from "./components/AddSeatsModal";
import { AdminConsoleView } from "./components/AdminConsoleView";
import { AuthView } from "./components/AuthView";
import { BookTicketsModal } from "./components/BookTicketsModal";
import { EventCard } from "./components/EventCard";
import { EventFilters } from "./components/EventFilters";
import { EventFormModal } from "./components/EventFormModal";
import { MyBookingsView } from "./components/MyBookingsView";
import { Navbar } from "./components/Navbar";
import { Toast } from "./components/Toast";

const EMPTY_FILTERS = {
  name: "",
  venue: "",
  category: "",
  start_date: "",
  end_date: "",
  min_price: "",
  max_price: "",
};

export function App() {
  const [token, setToken] = useState(() => getStoredToken());
  const [user, setUser] = useState(() => getStoredUser());
  const [activeTab, setActiveTab] = useState("events");

  const [events, setEvents] = useState([]);
  const [adminEvents, setAdminEvents] = useState([]);
  const [includePastAdmin, setIncludePastAdmin] = useState(false);
  const [bookings, setBookings] = useState([]);
  const [filters, setFilters] = useState(EMPTY_FILTERS);
  const [loadingEvents, setLoadingEvents] = useState(false);
  const [loadingBookings, setLoadingBookings] = useState(false);

  const [bookingEvent, setBookingEvent] = useState(null);
  const [editingEvent, setEditingEvent] = useState(null);
  const [showCreateModal, setShowCreateModal] = useState(false);
  const [seatsEvent, setSeatsEvent] = useState(null);
  const [toast, setToast] = useState(null);

  const showToast = useCallback((message, type = "success") => {
    setToast({ message, type });
  }, []);

  useEffect(() => {
    if (!toast) return undefined;
    const timer = setTimeout(() => setToast(null), 4000);
    return () => clearTimeout(timer);
  }, [toast]);

  const handleLogout = useCallback(() => {
    clearAuthSession();
    setToken(null);
    setUser(null);
    setEvents([]);
    setBookings([]);
    setActiveTab("events");
  }, []);

  const loadEvents = useCallback(
    async (activeFilters = EMPTY_FILTERS) => {
      if (!token) return;
      setLoadingEvents(true);
      try {
        const hasFilters = Object.values(activeFilters).some((v) => String(v).trim() !== "");
        const data = hasFilters
          ? await eventsApi.search(activeFilters)
          : await eventsApi.list(false);
        setEvents(data);
      } catch (err) {
        if (err.status === 401) handleLogout();
        else showToast(err.message, "error");
      } finally {
        setLoadingEvents(false);
      }
    },
    [token, handleLogout, showToast]
  );

  const loadAdminEvents = useCallback(
    async (includePast = includePastAdmin) => {
      if (!token || user?.role !== "admin") return;
      try {
        const data = await eventsApi.list(includePast);
        setAdminEvents(data);
      } catch (err) {
        showToast(err.message, "error");
      }
    },
    [token, user?.role, includePastAdmin, showToast]
  );

  const loadBookings = useCallback(async () => {
    if (!token) return;
    setLoadingBookings(true);
    try {
      const data = await bookingsApi.mine();
      setBookings(data);
    } catch (err) {
      if (err.status === 401) handleLogout();
      else showToast(err.message, "error");
    } finally {
      setLoadingBookings(false);
    }
  }, [token, handleLogout, showToast]);

  useEffect(() => {
    if (!token) return;
    authApi
      .me()
      .then((freshUser) => {
        setUser(freshUser);
        saveAuthSession(token, freshUser);
      })
      .catch(() => handleLogout());
  }, [token, handleLogout]);

  useEffect(() => {
    if (!token) return;
    loadEvents(filters);
    loadBookings();
  }, [token]); // eslint-disable-line react-hooks/exhaustive-deps

  useEffect(() => {
    if (token && user?.role === "admin") {
      loadAdminEvents(includePastAdmin);
    }
  }, [token, user?.role, includePastAdmin, loadAdminEvents]);

  const handleAuthenticated = (newToken, newUser) => {
    saveAuthSession(newToken, newUser);
    setToken(newToken);
    setUser(newUser);
    setActiveTab("events");
    showToast(`Welcome back, ${newUser.name}!`);
  };

  const refreshAll = async () => {
    await Promise.all([
      loadEvents(filters),
      loadBookings(),
      user?.role === "admin" ? loadAdminEvents(includePastAdmin) : Promise.resolve(),
    ]);
  };

  const handleBookConfirm = async (eventId, tickets) => {
    await eventsApi.book(eventId, tickets);
    setBookingEvent(null);
    await refreshAll();
    showToast(`Successfully booked ${tickets} ${tickets === 1 ? "ticket" : "tickets"}!`);
  };

  const handleCancelBooking = async (bookingId) => {
    try {
      await bookingsApi.cancel(bookingId);
      await refreshAll();
      showToast("Booking cancelled and seats restored.");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  const handleSaveEvent = async (payload, eventId) => {
    if (eventId) {
      await eventsApi.update(eventId, payload);
      setEditingEvent(null);
      showToast("Event updated successfully.");
    } else {
      await eventsApi.create(payload);
      setShowCreateModal(false);
      showToast("New event published!");
    }
    await refreshAll();
  };

  const handleAddSeatsConfirm = async (eventId, seats) => {
    await eventsApi.addSeats(eventId, seats);
    setSeatsEvent(null);
    await refreshAll();
    showToast(`Added ${seats} seats to event.`);
  };

  const handleDeleteEvent = async (event) => {
    if (!window.confirm(`Delete "${event.name}" (${event.event_code})?`)) return;
    try {
      await eventsApi.remove(event.id);
      await refreshAll();
      showToast("Event deleted.");
    } catch (err) {
      showToast(err.message, "error");
    }
  };

  if (!token || !user) {
    return (
      <>
        <AuthView onAuthenticated={handleAuthenticated} />
        <Toast toast={toast} onDismiss={() => setToast(null)} />
      </>
    );
  }

  const isAdmin = user.role === "admin";
  const confirmedBookingsCount = bookings.filter((b) => b.status === "confirmed").length;
  const totalSeatsAcrossEvents = events.reduce((acc, ev) => acc + ev.seats_available, 0);

  return (
    <div className="min-h-screen bg-slate-50">
      <Navbar
        user={user}
        activeTab={activeTab}
        onTabChange={setActiveTab}
        onLogout={handleLogout}
        bookingsCount={confirmedBookingsCount}
      />

      <main className="mx-auto max-w-7xl px-4 py-8 sm:px-6 lg:px-8">
        {activeTab === "events" && (
          <div className="space-y-6">
            <section className="relative overflow-hidden rounded-3xl bg-gradient-to-r from-indigo-600 via-indigo-700 to-violet-700 p-6 text-white shadow-lg sm:p-8">
              <div className="flex flex-col justify-between gap-6 lg:flex-row lg:items-center">
                <div>
                  <div className="inline-flex items-center gap-2 rounded-full bg-white/15 px-3 py-1 text-xs font-semibold uppercase tracking-wider">
                    <Sparkles className="h-3.5 w-3.5" />
                    <span>Upcoming Live Events</span>
                  </div>
                  <h1 className="font-display mt-3 text-2xl font-extrabold sm:text-3xl">
                    Find your next unforgettable experience
                  </h1>
                  <p className="mt-1.5 max-w-2xl text-sm text-indigo-100">
                    Search by venue, category, date range, or ticket price and reserve seats instantly.
                  </p>
                </div>

                <div className="flex flex-wrap items-center gap-3">
                  <div className="rounded-2xl bg-white/10 px-4 py-3 backdrop-blur-sm">
                    <p className="text-xs text-indigo-100">Upcoming Events</p>
                    <p className="font-display text-2xl font-bold">{events.length}</p>
                  </div>
                  <div className="rounded-2xl bg-white/10 px-4 py-3 backdrop-blur-sm">
                    <p className="text-xs text-indigo-100">Open Seats</p>
                    <p className="font-display text-2xl font-bold">{totalSeatsAcrossEvents}</p>
                  </div>
                  {isAdmin && (
                    <button
                      type="button"
                      onClick={() => setShowCreateModal(true)}
                      className="inline-flex items-center gap-2 rounded-2xl bg-white px-4 py-3 text-sm font-bold text-indigo-700 shadow-sm transition hover:bg-indigo-50"
                    >
                      <Plus className="h-4 w-4" />
                      Add Event
                    </button>
                  )}
                </div>
              </div>
            </section>

            <EventFilters
              filters={filters}
              onChange={setFilters}
              onApply={() => loadEvents(filters)}
              onReset={() => {
                setFilters(EMPTY_FILTERS);
                loadEvents(EMPTY_FILTERS);
              }}
            />

            {loadingEvents ? (
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
                {[1, 2, 3].map((n) => (
                  <div key={n} className="h-64 animate-pulse rounded-2xl bg-slate-200/70" />
                ))}
              </div>
            ) : events.length === 0 ? (
              <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-12 text-center">
                <CalendarDays className="mx-auto h-10 w-10 text-slate-400" />
                <h3 className="font-display mt-3 text-lg font-bold text-slate-900">
                  No matching upcoming events
                </h3>
                <p className="mt-1 text-sm text-slate-500">
                  Try clearing or adjusting your search filters.
                </p>
              </div>
            ) : (
              <div className="grid grid-cols-1 gap-5 md:grid-cols-2 lg:grid-cols-3">
                {events.map((event) => (
                  <EventCard
                    key={event.id}
                    event={event}
                    isAdmin={isAdmin}
                    onBook={setBookingEvent}
                    onEdit={setEditingEvent}
                    onAddSeats={setSeatsEvent}
                    onDelete={handleDeleteEvent}
                  />
                ))}
              </div>
            )}
          </div>
        )}

        {activeTab === "bookings" && (
          <div className="space-y-5">
            <div className="flex items-center justify-between">
              <div>
                <h1 className="font-display text-2xl font-extrabold text-slate-900">My Bookings</h1>
                <p className="mt-1 text-sm text-slate-500">
                  Review your reservations or cancel upcoming bookings before the event starts.
                </p>
              </div>
              <span className="inline-flex items-center gap-1.5 rounded-full bg-indigo-50 px-3 py-1 text-xs font-semibold text-indigo-700">
                <Ticket className="h-3.5 w-3.5" />
                {confirmedBookingsCount} Active
              </span>
            </div>

            <MyBookingsView
              bookings={bookings}
              loading={loadingBookings}
              onCancelBooking={handleCancelBooking}
              onBrowseEvents={() => setActiveTab("events")}
            />
          </div>
        )}

        {activeTab === "admin" && isAdmin && (
          <AdminConsoleView
            events={adminEvents}
            includePast={includePastAdmin}
            onToggleIncludePast={setIncludePastAdmin}
            onCreateEvent={() => setShowCreateModal(true)}
            onEditEvent={setEditingEvent}
            onAddSeats={setSeatsEvent}
            onDeleteEvent={handleDeleteEvent}
          />
        )}
      </main>

      {bookingEvent && (
        <BookTicketsModal
          event={bookingEvent}
          onClose={() => setBookingEvent(null)}
          onConfirm={handleBookConfirm}
        />
      )}

      {(showCreateModal || editingEvent) && (
        <EventFormModal
          initialEvent={editingEvent}
          onClose={() => {
            setShowCreateModal(false);
            setEditingEvent(null);
          }}
          onSave={handleSaveEvent}
        />
      )}

      {seatsEvent && (
        <AddSeatsModal
          event={seatsEvent}
          onClose={() => setSeatsEvent(null)}
          onConfirm={handleAddSeatsConfirm}
        />
      )}

      <Toast toast={toast} onDismiss={() => setToast(null)} />
    </div>
  );
}

export default App;
