export default function Settings() {
  return (
    <div className="space-y-4">
      <h1 className="text-xl font-bold">Настройки</h1>
      <div className="bg-gray-900 p-4 rounded-2xl border border-gray-800 space-y-4">
        <div className="flex justify-between items-center">
          <span>Тактильный отклик (Вибрация)</span>
          <input type="checkbox" defaultChecked className="toggle" />
        </div>
        <div className="flex justify-between items-center">
          <span>Звуковые эффекты</span>
          <input type="checkbox" defaultChecked className="toggle" />
        </div>
      </div>
      
      {/* Кнопка админ-панели (скрытая/видимая для админа) */}
      <div className="pt-4">
        <button className="w-full bg-red-600/20 border border-red-500/30 text-red-400 p-3 rounded-xl font-semibold text-sm">
          👑 Админ-панель (SuperAdmin)
        </button>
      </div>
    </div>
  );
}
