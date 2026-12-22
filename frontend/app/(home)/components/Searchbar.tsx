"use client";

import axios from "axios";
import { FormEvent, useState, useEffect } from "react";
import { useDispatch } from "react-redux";
import {
  FETCH_COMMENT_DATA_SUCCESS,
  YOUTUBE_LINK,
} from "@/lib/store/Reducer/constant";

export default function Searchbar() {
  const dispatch = useDispatch();
  const [models, setModels] = useState<string[]>([]);
  const [ready, setReady] = useState(false);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  useEffect(() => {
    axios
      .get("/api/flask/health")
      .then(({ data }) => {
        setModels(data.models);
        setReady(data.youtube);
      })
      .catch(() =>
        setError(
          "Start the Flask server and load a trained model to analyze comments.",
        ),
      );
  }, []);

  async function submit(event: FormEvent<HTMLFormElement>) {
    event.preventDefault();
    const params = Object.fromEntries(new FormData(event.currentTarget));
    setError("");
    setBusy(true);
    dispatch({ type: FETCH_COMMENT_DATA_SUCCESS, payload: [] });
    dispatch({ type: YOUTUBE_LINK, payload: "" });
    try {
      const { data } = await axios.get("/api/flask/get_comments_analysis", {
        params: { ...params, all: 1 },
        timeout: 180000,
      });
      dispatch({ type: FETCH_COMMENT_DATA_SUCCESS, payload: data.comments });
      dispatch({ type: YOUTUBE_LINK, payload: data.videoId });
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
      className="my-8 flex w-full max-w-2xl flex-col gap-5 rounded-2xl border bg-white p-6 shadow-sm"
      onSubmit={submit}
    >
      <label className="text-sm font-semibold">
        YouTube link
        <input
          required
          name="youtubeLink"
          type="url"
          placeholder="https://www.youtube.com/watch?v=…"
          className="searchbar-input mt-2"
        />
      </label>
      <div className="flex flex-wrap items-end gap-4">
        <label className="flex-1 text-sm font-semibold">
          Model
          <select name="model" className="searchbar-input mt-2" required>
            {models.map((name) => (
              <option key={name}>{name}</option>
            ))}
          </select>
        </label>
        <label className="flex-1 text-sm font-semibold">
          Comments
          <select
            name="comment"
            defaultValue="50"
            className="searchbar-input mt-2"
          >
            {[12, 25, 50, 100].map((n) => (
              <option key={n}>{n}</option>
            ))}
          </select>
        </label>
        <button className="searchbar-btn" disabled={busy || !ready}>
          {busy ? "Analyzing…" : "Analyze"}
        </button>
      </div>
      {error ? (
        <p role="alert">{error}</p>
      ) : (
        models.length > 0 &&
        !ready && (
          <p className="text-sm text-slate-600">
            YouTube needs a server API key. You can still analyze a single
            comment.
          </p>
        )
      )}
    </form>
  );
}
