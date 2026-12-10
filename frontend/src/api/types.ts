export type Category = "concert" | "conference" | "sports" | "theatre";

export interface User {
  id: number;
  name: string;
  email: string;
  role: "user" | "admin";
}

export interface EventItem {
  id: number;
  event_code: string;
  name: string;
  venue: string;
  category: Category;
  starts_at: string;
  ticket_price: number;
  seats_available: number;
}

export interface EventSummary extends Omit<EventItem, "seats_available"> {}

export interface Booking {
  id: number;
  user_id: number;
  event_id: number;
  tickets: number;
  total_price: number;
  booked_at: string;
  status: "confirmed" | "cancelled";
  event: EventSummary;
}

export interface Page<T> {
  items: T[];
  total: number;
  page: number;
  limit: number;
}
