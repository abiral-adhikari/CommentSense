import Link from "next/link";
import React from "react";

export default function AnalysisSection({
  children,
  isYoutubeAnalysis: video,
}: {
  children: React.ReactNode;
  isYoutubeAnalysis: boolean;
}) {
  return (
    <section className="mx-auto flex w-full max-w-4xl flex-col items-center px-5 py-10">
      <nav
        className="flex rounded-full border border-slate-200 bg-white p-1 shadow-sm"
        aria-label="Analysis mode"
      >
        {["YouTube video", "Single comment"].map((name, i) => (
          <Link
            key={name}
            href={i ? "/predict" : "/"}
            aria-current={video === (i === 0) ? "page" : undefined}
            className="rounded-full px-5 py-2 text-sm font-semibold text-slate-600 aria-[current=page]:bg-slate-900 aria-[current=page]:text-white"
          >
            {name}
          </Link>
        ))}
      </nav>
      <h1 className="mt-10 text-center text-4xl font-bold tracking-tight text-slate-900 sm:text-5xl">
        {video
          ? "How did the audience react?"
          : "Compare sentiment predictions"}
      </h1>
      <p className="mt-4 max-w-lg text-center text-slate-600">
        {video
          ? "Paste a YouTube link to score the latest English-language comments and export the results."
          : "Enter one English comment to compare the positive, neutral and negative scores from each available model."}
      </p>
      {children}
    </section>
  );
}
