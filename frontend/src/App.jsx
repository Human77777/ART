import { useState } from 'react';

import Dashboard from './components/Dashboard.jsx';
import { getInitialLanguage, translations } from './i18n.js';
import Home from './pages/Home.jsx';

export default function App() {
  const [activePage, setActivePage] = useState('home');
  const [selectedResult, setSelectedResult] = useState(null);
  const [language, setLanguage] = useState(getInitialLanguage);
  const t = translations[language];

  function showResult(result) {
    setSelectedResult(result);
    setActivePage('home');
  }

  function toggleLanguage() {
    const nextLanguage = language === 'zh' ? 'en' : 'zh';
    localStorage.setItem('language', nextLanguage);
    setLanguage(nextLanguage);
  }

  return (
    <main className="min-h-screen text-slate-900">
      <nav className="border-b border-slate-200 bg-white">
        <div className="mx-auto flex max-w-6xl items-center justify-between px-6 py-4">
          <div>
            <p className="text-sm font-semibold uppercase tracking-wide text-indigo-600">
              AI Resume Matcher
            </p>
            <h1 className="text-xl font-bold">{t.appSubtitle}</h1>
          </div>
          <div className="flex items-center gap-2">
            <button
              className={navClass(activePage === 'home')}
              onClick={() => setActivePage('home')}
              type="button"
            >
              {t.navAnalyze}
            </button>
            <button
              className={navClass(activePage === 'history')}
              onClick={() => setActivePage('history')}
              type="button"
            >
              {t.navHistory}
            </button>
            <button
              className="rounded-lg border border-slate-200 bg-white px-4 py-2 text-sm font-semibold text-slate-700 transition hover:bg-slate-50"
              onClick={toggleLanguage}
              type="button"
            >
              {t.languageLabel}
            </button>
          </div>
        </div>
      </nav>

      {activePage === 'history' ? (
        <Dashboard onSelectResult={showResult} t={t} />
      ) : (
        <Home
          initialResult={selectedResult}
          language={language}
          onResult={setSelectedResult}
          t={t}
        />
      )}
    </main>
  );
}

function navClass(active) {
  return [
    'rounded-lg px-4 py-2 text-sm font-semibold transition',
    active ? 'bg-indigo-600 text-white' : 'bg-slate-100 text-slate-700',
  ].join(' ');
}
