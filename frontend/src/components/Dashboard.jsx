import { useEffect, useState } from 'react';

import { getHistory, getHistoryDetail } from '../api.js';

export default function Dashboard({ onSelectResult, t }) {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  useEffect(() => {
    let active = true;
    getHistory()
      .then((data) => {
        if (active) setItems(data);
      })
      .catch((requestError) => {
        if (active) setError(requestError.message);
      })
      .finally(() => {
        if (active) setLoading(false);
      });
    return () => {
      active = false;
    };
  }, []);

  async function handleOpen(id) {
    setError('');
    try {
      const detail = await getHistoryDetail(id);
      onSelectResult(detail);
    } catch (requestError) {
      setError(requestError.message);
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <div className="mb-6">
        <h2 className="text-3xl font-bold">{t.historyTitle}</h2>
        <p className="text-slate-500">
          {t.historyDescription}
        </p>
      </div>

      {loading ? <p className="text-slate-500">{t.loadingHistory}</p> : null}
      {error ? (
        <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm font-medium text-red-700">
          {error}
        </div>
      ) : null}
      {!loading && !items.length ? (
        <div className="rounded-2xl border border-dashed border-slate-300 bg-white p-8 text-center text-slate-500">
          {t.noHistory}
        </div>
      ) : null}

      <div className="grid gap-4">
        {items.map((item) => (
          <button
            className="rounded-2xl border border-slate-200 bg-white p-5 text-left shadow-sm transition hover:border-indigo-300 hover:shadow-md"
            key={item.id}
            onClick={() => handleOpen(item.id)}
            type="button"
          >
            <div className="flex flex-wrap items-start justify-between gap-4">
              <div>
                <p className="text-sm font-semibold text-indigo-600">{item.file_name}</p>
                <h3 className="text-lg font-bold">{item.job_summary}</h3>
                <p className="text-sm text-slate-500">
                  {new Date(item.created_at).toLocaleString()}
                </p>
              </div>
              <span className="rounded-full bg-indigo-50 px-4 py-2 font-bold text-indigo-700">
                {Math.round(item.match_score)}%
              </span>
            </div>
            <p className="mt-3 text-sm text-slate-500">
              {t.matched}: {item.matched_skills.join(', ') || t.none} | {t.missing}:{' '}
              {item.missing_skills.join(', ') || t.none}
            </p>
          </button>
        ))}
      </div>
    </div>
  );
}
