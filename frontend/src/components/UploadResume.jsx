export default function UploadResume({ file, onChange, t }) {
  return (
    <section className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4">
        <h3 className="text-lg font-bold">{t.uploadTitle}</h3>
        <p className="text-sm text-slate-500">{t.uploadDescription}</p>
      </div>

      <label className="flex cursor-pointer flex-col items-center justify-center rounded-2xl border-2 border-dashed border-slate-300 bg-slate-50 px-6 py-10 text-center transition hover:border-indigo-400 hover:bg-indigo-50">
        <span className="mb-2 text-base font-semibold text-slate-800">
          {file ? file.name : t.chooseResume}
        </span>
        <span className="text-sm text-slate-500">
          {t.uploadHint}
        </span>
        <input
          accept=".pdf,.docx,.txt,.tex"
          className="hidden"
          onChange={(event) => onChange(event.target.files?.[0] || null)}
          type="file"
        />
      </label>
    </section>
  );
}
