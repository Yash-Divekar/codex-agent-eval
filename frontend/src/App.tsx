import { Link, Route, Routes } from "react-router-dom";
import Compare from "./pages/Compare";
import Dashboard from "./pages/Dashboard";

export default function App() {
  return (
    <div className="min-h-screen bg-canvas text-slate-100">
      <header className="border-b border-line bg-panel/70">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-5 py-4">
          <Link to="/" className="text-lg font-semibold tracking-wide">
            Agent Eval
          </Link>
          <div className="rounded bg-accent px-3 py-1 text-sm font-medium text-white">
            Anthropic middleware
          </div>
        </div>
      </header>
      <main className="mx-auto max-w-6xl px-5 py-6">
        <Routes>
          <Route path="/" element={<Dashboard />} />
          <Route path="/compare/:a/:b" element={<Compare />} />
        </Routes>
      </main>
    </div>
  );
}
