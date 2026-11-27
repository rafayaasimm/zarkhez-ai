import { Component } from "react";

/** If any part of the screen crashes, show a short message and a retry button instead of a blank page. */
export default class ErrorBoundary extends Component {
  state = { failed: false };

  static getDerivedStateFromError() {
    return { failed: true };
  }

  componentDidCatch(error) {
    console.error("Zarkhez screen error:", error);
  }

  render() {
    if (!this.state.failed) return this.props.children;
    return (
      <div className="app">
        <section className="card error-card" role="alert" style={{ marginTop: 24 }}>
          <p className="ur reply-ur" dir="rtl">اسکرین میں خرابی آ گئی۔ دوبارہ کوشش کریں۔</p>
          <p>Something went wrong on this screen. Please try again.</p>
          <button type="button" className="send-btn" onClick={() => window.location.reload()}>
            <span className="ur">دوبارہ کوشش</span> <small>Try again</small>
          </button>
        </section>
      </div>
    );
  }
}
