"use client";

import axios from "axios";
import { FormEvent, useState } from "react";
import { useDispatch } from "react-redux";
import { ADD_TEXT, REMOVE_TEXT } from "@/lib/store/Reducer/constant";

export default function TextbarEntry() {
  const dispatch = useDispatch();
  const [text, setText] = useState("");
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    setBusy(true);
    setError("");
    dispatch({ type: REMOVE_TEXT });
    try {
      const { data } = await axios.post(
        "/api/flask/single-comment-analysis",
        { text },
        { timeout: 180000 },
      );
      dispatch({ type: ADD_TEXT, payload: data });
    } catch (err) {
      setError(
        (axios.isAxiosError(err) && err.response?.data?.error) ||
          "Could not reach the analysis service.",
      );
    } finally {
      setBusy(false);
    }
  }
  return (
    <form
      className="mt-8 flex w-full max-w-2xl flex-col gap-4 rounded-2xl border bg-white p-6 shadow-sm"
      onSubmit={submit}
    >
      <label className="text-sm font-semibold">
        Comment
        <textarea
          required
          maxLength={2000}
          value={text}
          onChange={(e) => setText(e.target.value)}
          placeholder="I loved the soundtrack, but the ending felt rushed."
          rows={3}
          className="searchbar-input mt-2"
        />
      </label>
      <div className="flex items-center justify-between">
        <span className="text-sm text-slate-500">{text.length} / 2,000</span>
        <button disabled={busy || !text.trim()} className="searchbar-btn">
          {busy ? "Analyzing…" : "Analyze"}
        </button>
      </div>
      {error && <p role="alert">{error}</p>}
    </form>
  );
}
