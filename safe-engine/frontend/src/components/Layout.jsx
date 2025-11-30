/**
 * SAFE Platform Layout with Sidebar Navigation
 */

import { useState, useEffect } from 'react';
import { NavLink, Outlet, useLocation } from 'react-router-dom';
import {
  BarChart3,
  Radio,
  Target,
  Network,
  Building2,
  FlaskConical,
  Layers,
  AlertTriangle,
  Upload,
  Database,
  Shield,
  BookOpen,
  ChevronDown,
  ChevronRight,
  Menu,
  X
} from 'lucide-react';
import apiClient from '../api/client';

const navItems = [
  {
    section: 'INTELLIGENCE',
    icon: BarChart3,
    items: [
      { path: '/signals', label: 'Signals', icon: Radio },
      { path: '/ttps', label: 'TTPs', icon: Target },
      { path: '/patterns', label: 'Patterns', icon: Network },
      { path: '/systems', label: 'Systems Inventory', icon: Building2 },
    ]
  },
  {
    section: 'ANALYSIS',
    icon: FlaskConical,
    items: [
      { path: '/silos/q1', label: 'Q1: Rigorous Evidence', silo: 'Q1' },
      { path: '/silos/q2', label: 'Q2: Public Discourse', silo: 'Q2' },
      { path: '/silos/q3', label: 'Q3: Lived Experience', silo: 'Q3' },
      { path: '/silos/q4', label: 'Q4: Perpetrator Tactics', silo: 'Q4' },
      { path: '/silos/q5', label: 'Q5: System Enablement', silo: 'Q5' },
      { path: '/silos/q6', label: 'Q6: Prevention', silo: 'Q6' },
    ]
  },
  {
    section: 'FUSION',
    icon: Layers,
    items: [
      { path: '/fusion', label: 'Convergence Center', icon: Layers },
      { path: '/risk', label: 'Risk Geometry', icon: AlertTriangle },
    ]
  },
  {
    section: 'DATA SOURCES',
    icon: Database,
    items: [
      { path: '/upload', label: 'Upload Files', icon: Upload },
      { path: '/sources', label: 'APIs & Scrapers', icon: Database },
    ]
  },
  {
    section: 'GOVERNANCE',
    icon: Shield,
    items: [
      { path: '/quarantine', label: 'Quarantine/Sandbox', icon: Shield },
    ]
  },
  {
    section: 'SYSTEM',
    icon: BookOpen,
    items: [
      { path: '/constitution', label: 'Constitution', icon: BookOpen },
    ]
  }
];

const siloColors = {
  Q1: 'bg-blue-500',
  Q2: 'bg-purple-500',
  Q3: 'bg-green-500',
  Q4: 'bg-red-500',
  Q5: 'bg-orange-500',
  Q6: 'bg-cyan-500',
};

export default function Layout() {
  const [expandedSections, setExpandedSections] = useState({
    INTELLIGENCE: true,
    ANALYSIS: true,
    FUSION: true,
    'DATA SOURCES': false,
    GOVERNANCE: false,
    SYSTEM: false
  });
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [apiStatus, setApiStatus] = useState('checking');
  const [stats, setStats] = useState(null);
  const location = useLocation();

  useEffect(() => {
    checkApiHealth();
  }, []);

  const checkApiHealth = async () => {
    try {
      await apiClient.health();
      setApiStatus('connected');
      try {
        const statsData = await apiClient.getStats();
        setStats(statsData);
      } catch (e) {}
    } catch (err) {
      setApiStatus('disconnected');
    }
  };

  const toggleSection = (section) => {
    setExpandedSections(prev => ({
      ...prev,
      [section]: !prev[section]
    }));
  };

  return (
    <div className="min-h-screen flex" style={{ backgroundColor: 'rgb(17, 24, 39)' }}>
      {/* Sidebar */}
      <aside
        className={`${sidebarOpen ? 'w-64' : 'w-16'} transition-all duration-300 flex-shrink-0`}
        style={{ backgroundColor: 'rgb(31, 41, 55)', borderRight: '1px solid rgb(55, 65, 81)' }}
      >
        {/* Logo */}
        <div className="h-16 flex items-center justify-between px-4" style={{ borderBottom: '1px solid rgb(55, 65, 81)' }}>
          {sidebarOpen && (
            <div className="flex items-center gap-2">
              <span className="text-xl font-bold" style={{ color: 'rgb(139, 92, 246)' }}>SAFE</span>
              <span className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>v2.0</span>
            </div>
          )}
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="p-2 rounded hover:bg-gray-700"
            style={{ color: 'rgb(156, 163, 175)' }}
          >
            {sidebarOpen ? <X size={20} /> : <Menu size={20} />}
          </button>
        </div>

        {/* Navigation */}
        <nav className="p-2 overflow-y-auto" style={{ height: 'calc(100vh - 4rem)' }}>
          {navItems.map(({ section, icon: SectionIcon, items }) => (
            <div key={section} className="mb-2">
              {/* Section Header */}
              <button
                onClick={() => toggleSection(section)}
                className="w-full flex items-center justify-between px-3 py-2 rounded text-sm font-medium hover:bg-gray-700"
                style={{ color: 'rgb(156, 163, 175)' }}
              >
                <div className="flex items-center gap-2">
                  <SectionIcon size={16} />
                  {sidebarOpen && <span>{section}</span>}
                </div>
                {sidebarOpen && (
                  expandedSections[section] ? <ChevronDown size={16} /> : <ChevronRight size={16} />
                )}
              </button>

              {/* Section Items */}
              {expandedSections[section] && sidebarOpen && (
                <div className="mt-1 ml-4 space-y-1">
                  {items.map(({ path, label, icon: ItemIcon, silo }) => (
                    <NavLink
                      key={path}
                      to={path}
                      className={({ isActive }) => `
                        flex items-center gap-2 px-3 py-2 rounded text-sm
                        ${isActive ? 'bg-gray-700' : 'hover:bg-gray-700'}
                      `}
                      style={({ isActive }) => ({
                        color: isActive ? 'rgb(255, 255, 255)' : 'rgb(156, 163, 175)'
                      })}
                    >
                      {silo ? (
                        <span className={`w-2 h-2 rounded-full ${siloColors[silo]}`} />
                      ) : ItemIcon ? (
                        <ItemIcon size={14} />
                      ) : null}
                      <span>{label}</span>
                    </NavLink>
                  ))}
                </div>
              )}
            </div>
          ))}
        </nav>
      </aside>

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        {/* Header */}
        <header
          className="h-16 flex items-center justify-between px-6 flex-shrink-0"
          style={{ backgroundColor: 'rgb(31, 41, 55)', borderBottom: '1px solid rgb(55, 65, 81)' }}
        >
          <div>
            <h1 className="text-lg font-semibold" style={{ color: 'rgb(243, 244, 246)' }}>
              Harm Intelligence Platform
            </h1>
            <p className="text-xs" style={{ color: 'rgb(156, 163, 175)' }}>
              Constitutional AI for Domestic Violence Prevention
            </p>
          </div>

          <div className="flex items-center gap-6">
            {/* Stats */}
            {stats && (
              <div className="flex items-center gap-4 text-sm">
                <div>
                  <span style={{ color: 'rgb(96, 165, 250)' }}>{stats.signals?.total || 0}</span>
                  <span style={{ color: 'rgb(156, 163, 175)' }}> signals</span>
                </div>
                <div>
                  <span style={{ color: 'rgb(74, 222, 128)' }}>{stats.patterns?.total || 0}</span>
                  <span style={{ color: 'rgb(156, 163, 175)' }}> patterns</span>
                </div>
                <div>
                  <span style={{ color: 'rgb(251, 191, 36)' }}>{stats.ttps?.total || 0}</span>
                  <span style={{ color: 'rgb(156, 163, 175)' }}> TTPs</span>
                </div>
              </div>
            )}

            {/* API Status */}
            <div className="flex items-center gap-2 text-sm">
              <span
                className="w-2 h-2 rounded-full"
                style={{
                  backgroundColor: apiStatus === 'connected' ? 'rgb(74, 222, 128)' :
                                  apiStatus === 'disconnected' ? 'rgb(248, 113, 113)' :
                                  'rgb(251, 191, 36)'
                }}
              />
              <span style={{
                color: apiStatus === 'connected' ? 'rgb(74, 222, 128)' :
                       apiStatus === 'disconnected' ? 'rgb(248, 113, 113)' :
                       'rgb(251, 191, 36)'
              }}>
                {apiStatus === 'connected' ? 'API Connected' :
                 apiStatus === 'disconnected' ? 'API Offline' : 'Checking...'}
              </span>
            </div>
          </div>
        </header>

        {/* Page Content */}
        <main className="flex-1 overflow-auto p-6">
          <Outlet />
        </main>
      </div>
    </div>
  );
}
