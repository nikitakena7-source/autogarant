import { useState, useEffect } from 'react';
import Dashboard from './pages/Dashboard';
import Deals from './pages/Deals';
import Swap from './pages/Swap';
import Search from './pages/Search';
import Settings from './pages/Settings';

export default function App() {
  const [activeTab, setActiveTab] = useState<'home' | 'deals' | 'swap' | 'search' | 'settings'>('home');

  useEffect(() => {
    if (window.Telegram?.WebApp) {
      window.Telegram.WebApp.ready();
      window.Telegram.WebApp.expand();
    }
  }, []);

  return (
    <div className="min-h-screen bg-gray-950 text-white pb-24 select-none font-sans">
      <div className="p-4 max-w-md mx-auto">
        {activeTab === 'home' && <Dashboard />}
        {activeTab === 'deals' && <Deals />}
        {activeTab === 'swap' && <Swap />}
        {activeTab === 'search' && <Search />}
        {activeTab === 'settings' && <Settings />}
      </div>

      {/* Нижняя панель навигации */}
      <nav className="fixed bottom-0 left-0 w-full bg-gray-900/90 backdrop-blur-md border-t border-gray-800 p-2 flex justify-around items-center z-50">
        <button onClick={() => setActiveTab('home')} className={`flex flex-col items-center text-xs ${activeTab === 'home' ? 'text-violet-400 font-bold' : 'text-gray-400'}`}>
          <span className="text-lg">🏠</span> Главная
        </button>
        <button onClick={() => setActiveTab('deals')} className={`flex flex-col items-center text-xs ${activeTab === 'deals' ? 'text-violet-400 font-bold' : 'text-gray-400'}`}>
          <span className="text-lg">🤝</span> Сделки
        </button>
        <button onClick={() => setActiveTab('swap')} className={`flex flex-col items-center text-xs ${activeTab === 'swap' ? 'text-violet-400 font-bold' : 'text-gray-400'}`}>
          <span className="text-lg">💱</span> Обмен
        </button>
        <button onClick={() => setActiveTab('search')} className={`flex flex-col items-center text-xs ${activeTab === 'search' ? 'text-violet-400 font-bold' : 'text-gray-400'}`}>
          <span className="text-lg">🔍</span> Поиск
        </button>
        <button onClick={() => setActiveTab('settings')} className={`flex flex-col items-center text-xs ${activeTab === 'settings' ? 'text-violet-400 font-bold' : 'text-gray-400'}`}>
          <span className="text-lg">⚙️</span> Настройки
        </button>
      </nav>
    </div>
  );
}
