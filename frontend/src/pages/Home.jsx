import { useState } from 'react';

import { analyzeResume } from '../api.js';
import JobDescriptionInput from '../components/JobDescriptionInput.jsx';
import ResultCard from '../components/ResultCard.jsx';
import UploadResume from '../components/UploadResume.jsx';

const sampleJD = `熟悉 Python 或 Java，参与测试工具开发，定位性能和稳定性问题，与研发团队沟通缺陷修复。`;

export default function Home({ initialResult, onResult, t, language }) {
  const [resumeFile, setResumeFile] = useState(null);
  const [jobDescription, setJobDescription] = useState('');
  const [result, setResult] = useState(initialResult);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');

  async function handleAnalyze(event) {
    event.preventDefault();
    setError('');

    if (!resumeFile) {
      setError(t.uploadRequired);
      return;
    }
    if (!jobDescription.trim()) {
      setError(t.jdRequired);
      return;
    }

    setLoading(true);
    try {
      const data = await analyzeResume({ resumeFile, jobDescription, language });
      setResult(data);
      onResult(data);
    } catch (requestError) {
      setError(requestError.message);
    } finally {
      setLoading(false);
    }
  }

  return (
    <div className="mx-auto max-w-6xl px-6 py-8">
      <section className="mb-8 rounded-3xl bg-gradient-to-br from-indigo-600 to-slate-900 p-8 text-white shadow-xl">
        <p className="mb-3 text-sm font-semibold uppercase tracking-wide text-indigo-100">
          {t.heroEyebrow}
        </p>
        <h2 className="mb-3 max-w-3xl text-4xl font-bold">
          {t.heroTitle}
        </h2>
        <p className="max-w-2xl text-indigo-100">
          {t.heroDescription}
        </p>
      </section>

      <form className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]" onSubmit={handleAnalyze}>
        <UploadResume file={resumeFile} onChange={setResumeFile} t={t} />
        <JobDescriptionInput
          t={t}
          value={jobDescription}
          onChange={setJobDescription}
          onUseSample={() => setJobDescription(sampleJD)}
        />

        <div className="lg:col-span-2">
          {error ? (
            <div className="mb-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm font-medium text-red-700">
              {error}
            </div>
          ) : null}
          <button
            className="rounded-xl bg-indigo-600 px-6 py-3 font-semibold text-white shadow-lg shadow-indigo-200 transition hover:bg-indigo-700 disabled:cursor-not-allowed disabled:bg-slate-400"
            disabled={loading}
            type="submit"
          >
            {loading ? t.analyzing : t.analyze}
          </button>
        </div>
      </form>

      {result ? <ResultCard result={result} t={t} /> : null}
    </div>
  );
}
