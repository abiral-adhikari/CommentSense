export default function ModelResults() {
  return (
    <section className="w-full max-w-2xl py-6" aria-label="Historical results">
      <div className="mb-3 flex flex-wrap justify-between gap-1 text-sm text-slate-600">
        <h2 className="font-semibold">Test accuracy in the 2024 report</h2>
        <span>21,306 examples</span>
      </div>
      <div className="grid grid-cols-3 gap-3">
        {[
          ["LSTM", 91],
          ["GRU", 90],
          ["RNN", 88],
        ].map(([name, score]) => (
          <div key={name} className="rounded-xl border bg-white p-4">
            <div className="text-xs font-semibold text-slate-500">{name}</div>
            <div className="my-1 text-2xl font-bold text-slate-900">
              {score}%
            </div>
            <div className="h-1.5 rounded-full bg-indigo-50">
              <div
                className="h-full rounded-full bg-indigo-600"
                style={{ width: String(score) + "%" }}
              />
            </div>
          </div>
        ))}
      </div>
    </section>
  );
}
