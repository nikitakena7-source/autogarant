export default function Dashboard() {
  return (
    <div className="space-y-4">
      <div className="flex items-center space-x-3 bg-gray-900 p-4 rounded-2xl border border-gray-800">
        <div className="w-14 h-14 bg-violet-600 rounded-full flex items-center justify-center text-2xl font-bold">👤</div>
        <div>
          <h2 className="font-bold text-lg">Пользователь</h2>
          <p className="text-xs text-gray-400">ID: 123456789 • <span className="text-green-400">NEWBIE</span></p>
        </div>
      </div>

      <div className="bg-gradient-to-r from-violet-900/50 to-indigo-900/50 p-5 rounded-2xl border border-violet-500/30 shadow-lg">
        <p className="text-sm text-gray-300">Основной баланс</p>
        <h1 className="text-3xl font-extrabold mt-1">1,250.00 <span className="text-violet-400 text-lg">USDT</span></h1>
        <div className="grid grid-cols-2 gap-2 mt-4">
          <div className="bg-black/30 p-2 rounded-xl text-xs">
            <span className="text-gray-400">В холде:</span> <span className="font-semibold">300.00 USDT</span>
          </div>
          <div className="bg-black/30 p-2 rounded-xl text-xs">
            <span className="text-gray-400">Депозит:</span> <span className="font-semibold">500.00 USDT</span>
          </div>
        </div>
      </div>

      <div className="grid grid-cols-2 gap-3">
        <button className="bg-violet-600 hover:bg-violet-700 p-3 rounded-xl font-semibold text-sm transition">➕ Пополнить</button>
        <button className="bg-gray-800 hover:bg-gray-700 p-3 rounded-xl font-semibold text-sm transition">📤 Вывести</button>
      </div>
    </div>
  );
}
