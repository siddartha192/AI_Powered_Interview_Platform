
import { useCallback, useEffect, useState } from "react";
import api from "../api/axios";

function getErrorMessage(err, fallback) {
  const detail = err?.response?.data?.detail;

  return typeof detail === "string" ? detail : fallback;
}

function Notifications() {
  const [notifications, setNotifications] = useState([]);
  const [unreadOnly, setUnreadOnly] = useState(false);
  const [unreadCount, setUnreadCount] = useState(0);

  const [loading, setLoading] = useState(true);
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");
  const [message, setMessage] = useState("");

  const fetchNotifications = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const [listRes, countRes] = await Promise.all([
        api.get("/notifications/my", {
          params: { unread_only: unreadOnly },
        }),
        api.get("/notifications/unread-count"),
      ]);

      setNotifications(
        Array.isArray(listRes.data) ? listRes.data : []
      );

      setUnreadCount(countRes.data?.unread_count ?? 0);
    } catch (err) {
      setError(
        getErrorMessage(err, "Unable to load notifications.")
      );
    } finally {
      setLoading(false);
    }
  }, [unreadOnly]);

  useEffect(() => {
    fetchNotifications();
  }, [fetchNotifications]);

  async function markAsRead(notificationId) {
    if (busy || loading) return;

    setBusy(true);
    setError("");
    setMessage("");

    try {
      await api.patch(
        `/notifications/${notificationId}/read`
      );

      window.dispatchEvent(
        new Event("careerpilot-notifications-updated")
      );

      await fetchNotifications();
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to mark notification as read."
        )
      );
    } finally {
      setBusy(false);
    }
  }

  async function markAllAsRead() {
    if (busy || loading || unreadCount === 0) return;

    setBusy(true);
    setError("");
    setMessage("");

    try {
      const response = await api.patch(
        "/notifications/read-all"
      );

      setMessage(
        `${response.data.updated_count} notifications marked as read.`
      );

      window.dispatchEvent(
        new Event("careerpilot-notifications-updated")
      );

      await fetchNotifications();
    } catch (err) {
      setError(
        getErrorMessage(
          err,
          "Unable to update notifications."
        )
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <div className="cp-page">
      <section className="cp-header">
        <div>
          <p className="eyebrow">ACTIVITY FEED</p>
          <h1>Notifications</h1>

          <p>
            Stay updated on your CareerPilot activities.
            Unread: <strong>{unreadCount}</strong>
          </p>
        </div>

        <div className="cp-actions">
          <button
            type="button"
            className={`cp-tab ${!unreadOnly ? "active" : ""}`}
            disabled={loading || busy}
            onClick={() => setUnreadOnly(false)}
          >
            All
          </button>

          <button
            type="button"
            className={`cp-tab ${unreadOnly ? "active" : ""}`}
            disabled={loading || busy}
            onClick={() => setUnreadOnly(true)}
          >
            Unread ({unreadCount})
          </button>

          <button
            type="button"
            className="cp-secondary-btn"
            onClick={markAllAsRead}
            disabled={loading || busy || unreadCount === 0}
          >
            Mark All as Read
          </button>

          <button
            type="button"
            className="refresh-button"
            onClick={fetchNotifications}
            disabled={loading || busy}
          >
            {loading ? "Loading..." : "↻ Refresh"}
          </button>
        </div>
      </section>

      {error && (
        <div className="resume-alert resume-alert-error">
          {error}
        </div>
      )}

      {message && (
        <div className="resume-alert resume-alert-success">
          {message}
        </div>
      )}

      {loading ? (
        <div className="cp-card">
          Loading notifications...
        </div>
      ) : error ? (
        <div className="cp-card">
          <button
            className="cp-secondary-btn"
            onClick={fetchNotifications}
            disabled={busy}
          >
            Retry
          </button>
        </div>
      ) : notifications.length === 0 ? (
        <div className="cp-card">
          <h3>No notifications to display</h3>

          <p className="cp-muted">
            {unreadOnly
              ? "You have read all your notifications."
              : "Activity alerts will appear here as you use CareerPilot."}
          </p>
        </div>
      ) : (
        <div style={{ display: "grid", gap: 12 }}>
          {notifications.map((item) => (
            <article
              key={item.id}
              className={`cp-card ${
                !item.is_read ? "cp-notif-unread" : ""
              }`}
              style={{ marginBottom: 0 }}
            >
              <div className="cp-row-between">
                <div>
                  <span className="cp-badge">
                    {(item.type || "general").replaceAll("_", " ")}
                  </span>

                  <h3 style={{ margin: "8px 0 4px" }}>
                    {item.title}
                  </h3>
                </div>

                {!item.is_read ? (
                  <button
                    type="button"
                    className="cp-secondary-btn"
                    disabled={busy || loading}
                    onClick={() => markAsRead(item.id)}
                  >
                    Mark as Read
                  </button>
                ) : (
                  <span className="cp-muted">Read</span>
                )}
              </div>

              <p className="cp-muted">
                {item.message}
              </p>

              <span className="cp-muted">
                {item.created_at
                  ? new Date(item.created_at).toLocaleString()
                  : ""}
              </span>
            </article>
          ))}
        </div>
      )}
    </div>
  );
}

export default Notifications;
