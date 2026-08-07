import React from 'react';
import { LayoutDashboard, UploadCloud, FileText, ScanText, MessageSquare, Settings } from 'lucide-react';

export default function Sidebar({ activeTab, setActiveTab }) {
  const menuItems = [
    { id: 'dashboard', label: 'Patient Dashboard', icon: LayoutDashboard },
    { id: 'upload', label: 'Upload My Document', icon: UploadCloud },
    { id: 'ocr', label: 'Document Text View', icon: ScanText },
    { id: 'records', label: 'My Medical Records', icon: FileText },
    { id: 'chat', label: 'Ask AI Assistant', icon: MessageSquare },
    { id: 'settings', label: 'Settings & Help', icon: Settings }
  ];

  return (
    <aside className="sidebar">
      {menuItems.map((item) => {
        const Icon = item.icon;
        return (
          <button
            key={item.id}
            className={`nav-item ${activeTab === item.id ? 'active' : ''}`}
            onClick={() => setActiveTab(item.id)}
          >
            <Icon size={18} />
            <span>{item.label}</span>
          </button>
        );
      })}
    </aside>
  );
}
