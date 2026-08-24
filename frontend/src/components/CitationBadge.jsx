import { useState } from 'react';

/**
 * CitationBadge — Pill-shaped badge showing section/clause/page.
 * Teal accent color, clickable to toggle SourcePreview.
 */
export default function CitationBadge({ citation, index, isActive, onClick }) {
  const { section, clause, page } = citation;

  // Extract just the section number for compact display
  const sectionShort = section.replace(/^Section\s+/, '§');
  const label = clause
    ? `${sectionShort}, ${clause} · p.${page}`
    : `${sectionShort} · p.${page}`;

  return (
    <button
      onClick={() => onClick(index)}
      className={`badge-accent cursor-pointer select-none ${
        isActive ? 'ring-1 ring-teal-400/40 bg-teal-500/20' : ''
      }`}
      title={`${section}${clause ? `, Clause ${clause}` : ''}, Page ${page}`}
    >
      <svg className="w-3 h-3" fill="none" viewBox="0 0 24 24" stroke="currentColor" strokeWidth={2}>
        <path strokeLinecap="round" strokeLinejoin="round" d="M9 12h6m-6 4h6m2 5H7a2 2 0 01-2-2V5a2 2 0 012-2h5.586a1 1 0 01.707.293l5.414 5.414a1 1 0 01.293.707V19a2 2 0 01-2 2z" />
      </svg>
      <span>{label}</span>
    </button>
  );
}
