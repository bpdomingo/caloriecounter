import { NavLink, Route, Routes } from "react-router-dom";

import JournalPage from "./pages/JournalPage";
import MealDetailPage from "./pages/MealDetailPage";
import OnboardingPage from "./pages/OnboardingPage";
import TrendsPage from "./pages/TrendsPage";

const linkClasses = "rounded px-3 py-2 text-sm font-medium transition hover:bg-slate-800";

export default function App() {
  return (
    <div className="min-h-screen bg-slate-950 text-slate-100">
      <div
        style={{
          background: "#2563eb",
          color: "#ffffff",
          padding: "8px 16px",
          fontFamily:
            "ui-sans-serif, system-ui, -apple-system, BlinkMacSystemFont, 'Segoe UI', sans-serif",
          fontSize: "14px"
        }}
      >
        App loaded: navigation should appear below.
      </div>
      <header className="border-b border-slate-800">
        <nav className="mx-auto flex max-w-5xl items-center gap-3 px-4 py-4">
          <div className="text-lg font-semibold">Calorie Counter</div>
          <NavLink to="/onboarding" className={linkClasses}>
            Onboarding
          </NavLink>
          <NavLink to="/journal" className={linkClasses}>
            Journal
          </NavLink>
          <NavLink to="/trends" className={linkClasses}>
            Trends
          </NavLink>
        </nav>
      </header>
      <main className="mx-auto max-w-5xl px-4 py-6">
        <Routes>
          <Route path="/" element={<JournalPage />} />
          <Route path="/onboarding" element={<OnboardingPage />} />
          <Route path="/journal" element={<JournalPage />} />
          <Route path="/meals/:id" element={<MealDetailPage />} />
          <Route path="/trends" element={<TrendsPage />} />
        </Routes>
      </main>
    </div>
  );
}
