export default function Search() {
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">Поиск пользователя</h1>
      <div className="flex gap-2">
        <input type="text" placeholder="@username или Telegram ID" className="w-full bg-gray-900 border border-gray-800 p-3 rounded-xl text-sm focus:outline-none focus:border-violet-500" />
        <button className="bg-violet-600 px-4 rounded-xl">🔍</button>
      </div>
      <div className="text-center text-gray-500 text-sm mt-10">Введите ID или юзернейм для проверки репутации и отзывов.</div>
    </div>
  );
}
