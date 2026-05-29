export default function JobDescriptionInput({ value, onChange, onUseSample, t }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-start justify-between gap-4">
        <div>
          <h3 className="text-lg font-bold">{t.jdTitle}</h3>
          <p className="text-sm text-slate-500">
            {t.jdDescription}
          </p>
        </div>
        <button
          className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-200"
          onClick={onUseSample}
          type="button"
        >
          {t.useSample}
        </button>
      </div>

      <textarea
        className="h-72 w-full resize-none rounded-xl border border-slate-200 p-4 text-sm leading-6 outline-none transition focus:border-indigo-500 focus:ring-4 focus:ring-indigo-100"
        onChange={(event) => onChange(event.target.value)}
        placeholder={t.jdPlaceholder}
        value={value}
      />
    </section>
  );
}
