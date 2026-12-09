export default function Swap() {
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">Внутренний обмен</h1>
      <div className="bg-gray-900 p-4 rounded-2xl border border-gray-800 space-y-3">
        <div>
          <label className="text-xs text-gray-400">Отдаете (USDT)</label>
          <input type="number" placeholder="0.00" className="w-full bg-black/40 border border-gray-800 p-3 rounded-xl mt-1 text-lg focus:outline-none focus:border-violet-500" />
        </div>
        <div className="text-center">⬇️</div>
        <div>
          <label className="text-xs text-gray-400">Получаете (TON)</label>
          <input type="number" placeholder="0.00" disabled className="w-full bg-black/40 border border-gray-800 p-3 rounded-xl mt-1 text-lg text-gray-400" />
        </div>
        <button className="w-full bg-violet-600 hover:bg-violet-700 p-3 rounded-xl font-semibold transition mt-2">Обменять</button>
      </div>
    </div>
  );
}
