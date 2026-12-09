export default function Deals() {
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">Активные сделки</h1>
      <div className="bg-gray-900 p-4 rounded-2xl border border-gray-800 space-y-2">
        <div className="flex justify-between items-center">
          <span className="text-xs bg-violet-500/20 text-violet-400 px-2 py-1 rounded-lg">ХОЛД 72Ч</span>
          <span className="text-xs text-gray-400">#deal-uuid</span>
        </div>
        <h3 className="font-semibold">Покупка USDT / P2P</h3>
        <p className="text-sm font-bold text-green-400">150.00 USDT</p>
        <div className="bg-black/40 p-2 rounded-xl text-xs text-gray-300 flex justify-between">
          <span>Осталось до разморозки:</span>
          <span className="text-violet-400 font-mono font-bold">48:15:20</span>
        </div>
      </div>
    </div>
  );
}
