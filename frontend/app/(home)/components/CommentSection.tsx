"use client";

import { useState, useEffect } from "react";
import { Pagination } from "@nextui-org/react";
import { useSelector } from "react-redux";
import { CommentData } from "@/types";
import { RootState } from "@/lib/store/Reducer/store";
import AnalysisTabularView from "./YouTubeCommentAnalysisTablarView";
import ExportCSVButton from "./ExportCSVButton";

const columns = [
  { name: "Comment", uid: "comments" },
  { name: "Result", uid: "result" },
  { name: "Positive", uid: "pos_accuracy" },
  { name: "Neutral", uid: "neu_accuracy" },
  { name: "Negative", uid: "neg_accuracy" },
];

export default function CommentAnalysisSection() {
  const comments: CommentData[] = useSelector(
    (state: RootState) => state.CommentDataReducer,
  );
  const [page, setPage] = useState(1);
  useEffect(() => setPage(1), [comments]);
  if (!comments.length) return null;
  const rows = comments.slice((page - 1) * 12, page * 12).map((item, id) => ({
    id,
    comments: item.comment,
    result: item.type,
    pos_accuracy: item.positive_score,
    neu_accuracy: item.neutral_score,
    neg_accuracy: item.negative_score,
  }));
  return (
    <section className="mx-auto max-w-6xl px-5 py-6">
      <div className="mb-5 flex items-center justify-between">
        <h2 className="text-2xl font-semibold">{comments.length} comments</h2>
        <ExportCSVButton />
      </div>
      <AnalysisTabularView columnsHeader={columns} dataToView={rows} />
      <Pagination
        className="mt-5"
        showControls
        page={page}
        total={Math.ceil(comments.length / 12)}
        onChange={setPage}
      />
    </section>
  );
}
