/** @format */

import React from "react";
import Navbar from "@/components/Navbar";
import TextbarEntry from "./components/TextbarEntry";
import ResultsTablarView from "./components/TabularView";
import SentimentAnalysisSectionWrapper from "@/components/SentimentAnalysisSectionWrapper";

export default function Text() {
  return (
    <div className="flex min-h-screen flex-col">
      <Navbar />
      <SentimentAnalysisSectionWrapper isYoutubeAnalysis={false}>
        <TextbarEntry />
      </SentimentAnalysisSectionWrapper>

      <ResultsTablarView />
    </div>
  );
}
