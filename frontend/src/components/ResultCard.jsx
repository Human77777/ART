import { useState } from 'react';

import ScoreGauge from './ScoreGauge.jsx';

export default function ResultCard({ result, t }) {
  return (
    <section className="mt-8 space-y-6">
      <div className="grid gap-6 lg:grid-cols-[0.8fr_1.2fr]">
        <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
          <ScoreGauge label={t.overallMatchScore} score={result.match_score} />
          <div className="mt-6">
            <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-slate-500">
              {t.matchedSkills}
            </h3>
            <TagList items={result.matched_skills} tone="green" empty={t.noRequiredMatched} />
          </div>
          <div className="mt-6">
            <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-slate-500">
              {t.missingSkills}
            </h3>
            <TagList items={result.missing_skills} tone="red" empty={t.noMissingRequired} />
          </div>
          <div className="mt-6">
            <h3 className="mb-3 text-sm font-bold uppercase tracking-wide text-slate-500">
              {t.preferredMatches}
            </h3>
            <TagList items={result.preferred_matches} tone="blue" empty={t.noPreferredMatched} />
          </div>
          <div className="mt-6 rounded-xl bg-slate-50 p-4">
            <h3 className="mb-2 text-sm font-bold uppercase tracking-wide text-slate-500">
              {t.jdCleaning}
            </h3>
            <p className="text-sm leading-6 text-slate-700">
              {result.cleaned_jd_summary || t.noData}
            </p>
            <p className="mt-3 text-xs font-bold uppercase tracking-wide text-slate-500">
              {t.removedSections}
            </p>
            <MiniList
              empty={t.noRemovedSections}
              items={result.removed_jd_sections}
            />
          </div>
        </div>

        <div className="space-y-6">
          <Panel title={t.capabilityMatch}>
            <CapabilityScores items={result.capability_scores} t={t} />
          </Panel>
          <CopyablePanel
            copyText={asCopyText(result.resume_improvements)}
            t={t}
            title={t.resumeImprovements}
          >
            <BulletList items={result.resume_improvements} t={t} />
          </CopyablePanel>
          <CopyablePanel
            copyText={asCopyText(result.suggested_bullets)}
            t={t}
            title={t.suggestedBullets}
          >
            <BulletList items={result.suggested_bullets} t={t} />
          </CopyablePanel>
          <CopyablePanel
            copyText={result.cover_letter || ''}
            t={t}
            title={t.generatedCoverLetter}
          >
            <p className="whitespace-pre-wrap text-sm leading-7 text-slate-700">
              {result.cover_letter || t.noCoverLetter}
            </p>
          </CopyablePanel>
        </div>
      </div>
    </section>
  );
}

function asCopyText(items) {
  if (!items?.length) return '';
  return items.map((item) => `- ${item}`).join('\n');
}

function CapabilityScores({ items, t }) {
  if (!items?.length) {
    return <p className="text-sm text-slate-500">{t.noCapability}</p>;
  }

  return (
    <div className="space-y-4">
      {items.map((item) => (
        <div className="rounded-xl border border-slate-200 p-4" key={item.category}>
          <div className="mb-2 flex items-center justify-between gap-4">
            <div>
              <h4 className="font-bold text-slate-900">
                {translateOutputText(item.category, t)}
              </h4>
              <p className="text-xs text-slate-500">{t.weight}: {item.weight}</p>
            </div>
            <span className="text-xl font-black text-indigo-600">
              {Math.round(item.score)}%
            </span>
          </div>
          <div className="mb-3 h-2 overflow-hidden rounded-full bg-slate-200">
            <div
              className="h-full rounded-full bg-indigo-600"
              style={{ width: `${Math.min(Math.round(item.score), 100)}%` }}
            />
          </div>
          <div className="grid gap-3 md:grid-cols-2">
            <div>
              <p className="mb-2 text-xs font-bold uppercase tracking-wide text-emerald-700">
                {t.evidenceFound}
              </p>
              <MiniList items={item.matched_evidence} empty={t.noEvidence} t={t} />
            </div>
            <div>
              <p className="mb-2 text-xs font-bold uppercase tracking-wide text-red-700">
                {t.gapsToAddress}
              </p>
              <MiniList items={item.missing_requirements} empty={t.noGaps} t={t} />
            </div>
          </div>
        </div>
      ))}
    </div>
  );
}

function MiniList({ items, empty, t }) {
  if (!items?.length) {
    return <p className="text-sm text-slate-500">{empty}</p>;
  }

  return (
    <ul className="space-y-1">
      {items.slice(0, 5).map((item) => (
        <li className="text-sm text-slate-700" key={item}>
          {translateOutputText(item, t)}
        </li>
      ))}
    </ul>
  );
}

function translateOutputText(value, t) {
  if (!t?.outputMap) return value;
  return t.outputMap[value] || value;
}

function Panel({ title, children }) {
  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <h3 className="mb-4 text-lg font-bold">{title}</h3>
      {children}
    </div>
  );
}

function CopyablePanel({ title, children, copyText, t }) {
  const [copied, setCopied] = useState(false);

  async function copyContent() {
    if (!copyText) return;
    await navigator.clipboard.writeText(copyText);
    setCopied(true);
    window.setTimeout(() => setCopied(false), 1600);
  }

  return (
    <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
      <div className="mb-4 flex items-center justify-between gap-4">
        <h3 className="text-lg font-bold">{title}</h3>
        <button
          className="rounded-lg bg-slate-100 px-3 py-2 text-sm font-semibold text-slate-700 hover:bg-slate-200 disabled:cursor-not-allowed disabled:opacity-50"
          disabled={!copyText}
          onClick={copyContent}
          type="button"
        >
          {copied ? t.copied : t.copy}
        </button>
      </div>
      {children}
    </div>
  );
}

function BulletList({ items, t }) {
  if (!items?.length) {
    return <p className="text-sm text-slate-500">{t.noData}</p>;
  }

  return (
    <ul className="space-y-3">
      {items.map((item) => (
        <li className="rounded-xl bg-slate-50 p-3 text-sm leading-6 text-slate-700" key={item}>
          {item}
        </li>
      ))}
    </ul>
  );
}

function TagList({ items, tone, empty }) {
  if (!items?.length) {
    return <p className="text-sm text-slate-500">{empty}</p>;
  }

  const classes = {
    green: 'bg-emerald-50 text-emerald-700 ring-emerald-200',
    red: 'bg-red-50 text-red-700 ring-red-200',
    blue: 'bg-blue-50 text-blue-700 ring-blue-200',
  };

  return (
    <div className="flex flex-wrap gap-2">
      {items.map((item) => (
        <span
          className={`rounded-full px-3 py-1 text-sm font-semibold ring-1 ${classes[tone]}`}
          key={item}
        >
          {item}
        </span>
      ))}
    </div>
  );
}
