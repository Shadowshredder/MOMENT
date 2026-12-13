
import { useEffect, useState } from "react";
import {
  CalendarDays, MapPin, Ticket, Search, LogOut,
  Plus, Trash2, X, Users, Clock, LayoutDashboard
} from "lucide-react";
import "./App.css";

const API = "http://127.0.0.1:8000";

function getEventImage(category = "") {
  const value = category.toLowerCase();

  if (value.includes("music") || value.includes("concert")) {
    return "https://images.unsplash.com/photo-1501386761578-eac5c94b800a?w=900";
  }

  if (value.includes("tech") || value.includes("conference")) {
    return "https://images.unsplash.com/photo-1540575467063-178a50c2df87?w=900";
  }

  if (value.includes("food")) {
    return "https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=900";
  }

  if (value.includes("art") || value.includes("workshop")) {
    return "https://images.unsplash.com/photo-1513364776144-60967b0f800f?w=900";
  }

  if (value.includes("sport") || value.includes("fitness")) {
    return "https://images.unsplash.com/photo-1461896836934-ffe607ba8211?w=900";
  }

  return "https://images.unsplash.com/photo-1492684223066-81342ee5ff30?w=900";
}

function App() {
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [user, setUser] = useState(
    JSON.parse(localStorage.getItem("user") || "null")
  );
  const [page, setPage] = useState("events");
  const [events, setEvents] = useState([]);
  const [bookings, setBookings] = useState([]);
  const [authMode, setAuthMode] = useState("login");
  const [search, setSearch] = useState("");
  const [message, setMessage] = useState("");
  const [loading, setLoading] = useState(false);

  const [auth, setAuth] = useState({
    name: "", email: "", password: ""
  });

  const emptyEvent = {
    event_code: "", name: "", description: "", venue: "",
    category: "", event_date: "", ticket_price: "", total_seats: ""
  };

  const [eventForm, setEventForm] = useState(emptyEvent);
  const [editingId, setEditingId] = useState(null);

  async function request(path, options = {}) {
    const response = await fetch(`${API}${path}`, {
      ...options,
      headers: {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...options.headers
      }
    });

    const data = await response.json().catch(() => ({}));

    if (!response.ok) {
      throw new Error(data.detail || "Something went wrong");
    }

    return data;
  }

  function notify(text) {
    setMessage(text);
    setTimeout(() => setMessage(""), 3500);
  }

  async function authenticate(e) {
    e.preventDefault();
    setLoading(true);

    try {
      const path = authMode === "login" ? "/auth/login" : "/auth/register";

      const data = await request(path, {
        method: "POST",
        body: JSON.stringify(auth)
      });

      if (authMode === "register") {
        notify("Account created! Please log in.");
        setAuthMode("login");
      } else {
        localStorage.setItem("token", data.access_token);
        localStorage.setItem("user", JSON.stringify(data.user));
        setToken(data.access_token);
        setUser(data.user);
        notify("Welcome to MOMENT!");
      }
    } catch (error) {
      notify(error.message);
    } finally {
      setLoading(false);
    }
  }

  function logout() {
    localStorage.removeItem("token");
    localStorage.removeItem("user");
    setToken("");
    setUser(null);
    setEvents([]);
    setBookings([]);
    setPage("events");
  }

  async function loadEvents() {
    try {
      const data = await request(
        `/events/?name=${encodeURIComponent(search)}`
      );
      setEvents(data);
    } catch (error) {
      notify(error.message);
    }
  }

  async function loadBookings() {
    try {
      const data = await request("/bookings/");
      setBookings(data);
    } catch (error) {
      notify(error.message);
    }
  }

  useEffect(() => {
    if (token) {
      loadEvents();
      loadBookings();
    }
  }, [token]);

  useEffect(() => {
    if (token && page === "events") {
      const timer = setTimeout(loadEvents, 300);
      return () => clearTimeout(timer);
    }
  }, [search]);

  async function bookEvent(event) {
    const quantity = Number(
      window.prompt(`How many tickets for ${event.name}?`, "1")
    );

    if (!Number.isInteger(quantity) || quantity < 1) return;

    try {
      await request("/bookings/", {
        method: "POST",
        body: JSON.stringify({
          event_id: event.id,
          quantity
        })
      });
      notify("Your tickets are booked successfully!");
      loadEvents();
      loadBookings();
    } catch (error) {
      notify(error.message);
    }
  }

  async function cancelBooking(id) {
    if (!window.confirm("Are you sure you want to cancel this booking?")) return;

    try {
      const data = await request(`/bookings/${id}`, {
        method: "DELETE"
      });
      notify(data.message || "Booking cancelled");
      loadBookings();
      loadEvents();
    } catch (error) {
      notify(error.message);
    }
  }

  async function saveEvent(e) {
    e.preventDefault();

    try {
      const body = {
        ...eventForm,
        ticket_price: Number(eventForm.ticket_price),
        total_seats: Number(eventForm.total_seats),
        event_date: new Date(eventForm.event_date).toISOString()
      };

      if (editingId) {
        await request(`/events/${editingId}`, {
          method: "PUT",
          body: JSON.stringify(body)
        });
        notify("Event updated successfully");
      } else {
        await request("/events/", {
          method: "POST",
          body: JSON.stringify(body)
        });
        notify("Event created successfully");
      }

      setEventForm(emptyEvent);
      setEditingId(null);
      setPage("events");
      loadEvents();
    } catch (error) {
      notify(error.message);
    }
  }

  function editEvent(event) {
    setEventForm({
      event_code: event.event_code,
      name: event.name,
      description: event.description || "",
      venue: event.venue,
      category: event.category,
      event_date: event.event_date.slice(0, 16),
      ticket_price: event.ticket_price,
      total_seats: event.total_seats
    });
    setEditingId(event.id);
    setPage("admin");
  }

  async function deleteEvent(id) {
    if (!window.confirm("Delete this event?")) return;

    try {
      await request(`/events/${id}`, { method: "DELETE" });
      notify("Event deleted");
      loadEvents();
    } catch (error) {
      notify(error.message);
    }
  }

  async function addSeats(id) {
    const quantity = Number(window.prompt("How many seats should be added?"));

    if (!Number.isInteger(quantity) || quantity < 1) return;

    try {
      await request(`/events/${id}/seats?quantity=${quantity}`, {
        method: "POST"
      });
      notify("Seats added successfully");
      loadEvents();
    } catch (error) {
      notify(error.message);
    }
  }

  if (!token) {
    return (
      <div className="auth-page">
        <div className="auth-visual">
          <div className="brand"><Ticket size={28}/> MOMENT</div>
          <div>
            <span className="eyebrow">YOUR MOMENT STARTS HERE</span>
            <h1>Discover events.<br/>Create memories.</h1>
            <p>Find experiences, book your tickets and make every moment count.</p>
          </div>
          <div className="auth-bottom">Discover. Experience. Remember.</div>
        </div>

        <div className="auth-panel">
          <form className="auth-card" onSubmit={authenticate}>
            <span className="eyebrow">WELCOME TO MOMENT</span>
            <h2>{authMode === "login" ? "Welcome back" : "Create your account"}</h2>
            <p className="muted">Enter your details to continue.</p>

            {authMode === "register" && (
              <label>Full name
                <input required value={auth.name}
                  onChange={e => setAuth({...auth, name:e.target.value})}
                  placeholder="Your name"/>
              </label>
            )}

            {authMode === "login" && (
              <label>Name
                <input required value={auth.name}
                  onChange={e => setAuth({...auth, name:e.target.value})}
                  placeholder="Enter your name"/>
              </label>
            )}

            <label>Email address
              <input type="email" required value={auth.email}
                onChange={e => setAuth({...auth, email:e.target.value})}
                placeholder="you@example.com"/>
            </label>

            <label>Password
              <input type="password" required minLength="6"
                value={auth.password}
                onChange={e => setAuth({...auth, password:e.target.value})}
                placeholder="Enter your password"/>
            </label>

            <button className="primary full" disabled={loading}>
              {loading ? "Please wait..." :
                authMode === "login" ? "Sign in" : "Create account"}
            </button>

            <p className="switch-auth">
              {authMode === "login" ? "New to MOMENT?" : "Already have an account?"}
              <button type="button" className="link-button"
                onClick={() => setAuthMode(authMode === "login" ? "register" : "login")}>
                {authMode === "login" ? "Create account" : "Sign in"}
              </button>
            </p>
          </form>
        </div>
        {message && <div className="toast">{message}</div>}
      </div>
    );
  }

  return (
    <div className="app-shell min-h-screen w-full">
      <aside className="sidebar">
        <div className="brand"><Ticket size={26}/> MOMENT</div>
        <div className="side-label">MENU</div>

        <button className={page === "events" ? "nav active" : "nav"}
          onClick={() => setPage("events")}>
          <LayoutDashboard size={19}/> Discover Events
        </button>

        <button className={page === "bookings" ? "nav active" : "nav"}
          onClick={() => {setPage("bookings"); loadBookings();}}>
          <Ticket size={19}/> My Bookings
        </button>

        {user?.role === "admin" && (
          <button className={page === "admin" ? "nav active" : "nav"}
            onClick={() => {setEventForm(emptyEvent); setEditingId(null); setPage("admin");}}>
            <Plus size={19}/> Manage Events
          </button>
        )}

        <div className="sidebar-user">
          <div className="avatar">{user?.name?.charAt(0)?.toUpperCase()}</div>
          <div className="user-info">
            <strong>{user?.name}</strong>
            <span>{user?.role || "user"}</span>
          </div>
          <button className="icon-button" title="Sign out" onClick={logout}>
            <LogOut size={19}/>
          </button>
        </div>
      </aside>

      <main className="main-content min-w-0 flex-1">
        <header className="topbar">
          <div>
            <span className="eyebrow">EVENT BOOKING PLATFORM</span>
            <h2>{page === "events" ? "Discover Events" :
              page === "bookings" ? "My Bookings" : "Event Management"}</h2>
          </div>
          <div className="top-user">Hello, {user?.name} 👋</div>
        </header>

        {message && <div className="toast">{message}</div>}

        {page === "events" && (
          <>
            <section className="hero-banner">
              <div>
                <span className="eyebrow light">MAKE EVERY MOMENT COUNT</span>
                <h1>Find your next<br/>great experience.</h1>
                <p>Explore events and reserve your place today.</p>
              </div>
              <CalendarDays size={100} strokeWidth={1}/>
            </section>

            <div className="section-heading">
              <div>
                <h3>Upcoming experiences</h3>
                <p className="muted">Explore what's happening around you.</p>
              </div>
              <div className="search-box">
                <Search size={18}/>
                <input placeholder="Search events..." value={search}
                  onChange={e => setSearch(e.target.value)}/>
              </div>
            </div>

            <div className="event-grid">
              {events.map(event => (
                <article className="event-card" key={event.id}>
                  <div className="event-art">
                    <img
                      src={getEventImage(event.category)}
                      alt={`${event.category} event`}
                      loading="lazy"
                    />
                    <div className="event-art-overlay">
                      <CalendarDays size={30}/>
                      <span>{event.category}</span>
                    </div>
                  </div>

                  <div className="event-details">
                    <span className="category">{event.category}</span>
                    <h3>{event.name}</h3>
                    <p className="description">{event.description || "Join us for a memorable experience."}</p>
                    <div className="event-meta">
                      <span><MapPin size={15}/> {event.venue}</span>
                      <span><Clock size={15}/> {new Date(event.event_date).toLocaleString()}</span>
                    </div>
                    <div className="event-footer">
                      <div>
                        <strong className="price">₹{event.ticket_price}</strong>
                        <small>{event.available_seats} seats left</small>
                      </div>
                      <button className="primary" disabled={event.available_seats < 1}
                        onClick={() => bookEvent(event)}>
                        Book tickets
                      </button>
                    </div>
                    {user?.role === "admin" && (
                      <div className="admin-actions">
                        <button onClick={() => editEvent(event)}>Edit</button>
                        <button onClick={() => addSeats(event.id)}>Add seats</button>
                        <button onClick={() => deleteEvent(event.id)}>Delete</button>
                      </div>
                    )}
                  </div>
                </article>
              ))}
            </div>
            {events.length === 0 && <div className="empty-state">No upcoming events found.</div>}
          </>
        )}

        {page === "bookings" && (
          <section>
            <div className="section-heading">
              <div><h3>Your tickets</h3><p className="muted">Manage your event reservations.</p></div>
              <span className="count-pill">{bookings.length} bookings</span>
            </div>
            <div className="booking-list">
              {bookings.map(booking => (
                <article className="booking-card" key={booking.id}>
                  <div className="booking-icon"><Ticket size={28}/></div>
                  <div className="booking-info">
                    <h3>Booking #{booking.id}</h3>
                    <p>Event ID: {booking.event_id} · {booking.quantity} ticket(s)</p>
                    <span className={booking.status === "confirmed" ? "status confirmed" : "status cancelled"}>
                      {booking.status}
                    </span>
                  </div>
                  <div className="booking-price">
                    <strong>₹{booking.total_amount}</strong>
                    <small>Booked: {booking.booked_at ? new Date(booking.booked_at).toLocaleDateString() : "—"}</small>
                  </div>
                  {booking.status === "confirmed" && (
                    <button className="danger-outline" onClick={() => cancelBooking(booking.id)}>
                      Cancel
                    </button>
                  )}
                </article>
              ))}
            </div>
            {bookings.length === 0 && <div className="empty-state">You haven't booked any events yet.</div>}
          </section>
        )}

        {page === "admin" && user?.role === "admin" && (
          <section className="form-section">
            <div className="section-heading">
              <div><h3>{editingId ? "Update event" : "Create an event"}</h3>
                <p className="muted">Manage your event information.</p></div>
              {editingId && <button className="secondary" onClick={() => {
                setEditingId(null); setEventForm(emptyEvent);
              }}><X size={16}/> Cancel edit</button>}
            </div>

            <form className="event-form" onSubmit={saveEvent}>
              <label>Event code<input required value={eventForm.event_code}
                disabled={!!editingId}
                onChange={e => setEventForm({...eventForm,event_code:e.target.value})}/></label>
              <label>Event name<input required value={eventForm.name}
                onChange={e => setEventForm({...eventForm,name:e.target.value})}/></label>
              <label>Venue<input required value={eventForm.venue}
                onChange={e => setEventForm({...eventForm,venue:e.target.value})}/></label>
              <label>Category<input required value={eventForm.category}
                onChange={e => setEventForm({...eventForm,category:e.target.value})}/></label>
              <label>Date and time<input required type="datetime-local" value={eventForm.event_date}
                onChange={e => setEventForm({...eventForm,event_date:e.target.value})}/></label>
              <label>Ticket price (₹)<input required type="number" min="0.01" step="0.01"
                value={eventForm.ticket_price}
                onChange={e => setEventForm({...eventForm,ticket_price:e.target.value})}/></label>
              <label>Total seats<input required type="number" min="1"
                value={eventForm.total_seats}
                onChange={e => setEventForm({...eventForm,total_seats:e.target.value})}/></label>
              <label className="wide">Description<textarea value={eventForm.description}
                onChange={e => setEventForm({...eventForm,description:e.target.value})}/></label>
              <button className="primary wide">{editingId ? "Save changes" : "Create event"}</button>
            </form>
          </section>
        )}
      </main>
    </div>
  );
}

export default App;
