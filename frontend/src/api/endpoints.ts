import { request } from "./client";
import type { Booking, Category, EventItem, Page, User } from "./types";

export interface EventFilters {
  q?: string;
  category?: Category | "";
  date_from?: string;
  date_to?: string;
  min_price?: string;
  max_price?: string;
  sort?: string;
  include_past?: boolean;
  page?: number;
  limit?: number;
}

export interface EventInput {
  event_code: string;
  name: string;
  venue: string;
  category: Category;
  starts_at: string;
  ticket_price: number;
  seats_available: number;
}

export const api = {
  register: (body: { name: string; email: string; password: string }) =>
    request<User>("/api/auth/register", { method: "POST", body }),
  login: (body: { email: string; password: string }) =>
    request<{ access_token: string; user: User }>("/api/auth/login", { method: "POST", body }),
  me: () => request<User>("/api/auth/me"),

  searchEvents: (filters: EventFilters) =>
    request<Page<EventItem>>("/api/events/search", { query: { ...filters } }),
  createEvent: (body: EventInput) => request<EventItem>("/api/events", { method: "POST", body }),
  updateEvent: (id: number, body: Partial<EventInput>) =>
    request<EventItem>(`/api/events/${id}`, { method: "PUT", body }),
  deleteEvent: (id: number) => request<void>(`/api/events/${id}`, { method: "DELETE" }),
  addSeats: (id: number, seats: number) =>
    request<EventItem>(`/api/events/${id}/add-seats`, { method: "POST", body: { seats } }),

  book: (eventId: number, tickets: number) =>
    request<Booking>(`/api/events/${eventId}/book`, { method: "POST", body: { tickets } }),
  myBookings: () => request<Booking[]>("/api/bookings/me"),
  cancelBooking: (id: number) => request<Booking>(`/api/bookings/${id}/cancel`, { method: "POST" }),
};
