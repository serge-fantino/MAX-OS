import { useState } from 'react'
import { CheckSquare, Calendar, Map, Package, Brain } from 'lucide-react'
import TasksPanel from './TasksPanel'
import CalendarPanel from './CalendarPanel'
import MapPanel from './MapPanel'
import ObjectsPanel from './ObjectsPanel'
import MindmapsPanel from './MindmapsPanel'

export default function RightPanel({ tasks, events, filter, contextReason, onTasksChange, onEventsChange, onFilterChange, onAddReference, onOpenDetail }) {
  const [activeTab, setActiveTab] = useState('tasks') // 'tasks', 'events', 'map', 'objects', 'mindmaps'

  const tabs = [
    { id: 'tasks', label: 'Tâches', icon: CheckSquare },
    { id: 'events', label: 'Calendrier', icon: Calendar },
    { id: 'mindmaps', label: 'Mindmaps', icon: Brain },
    { id: 'objects', label: 'Objets', icon: Package },
    { id: 'map', label: 'Carte', icon: Map },
  ]

  return (
    <div className="h-full bg-white rounded-lg shadow-sm flex flex-col overflow-hidden">
      {/* Tabs Header */}
      <div className="border-b border-gray-200">
        <div className="flex">
          {tabs.map((tab) => {
            const Icon = tab.icon
            return (
              <button
                key={tab.id}
                onClick={() => setActiveTab(tab.id)}
                className={`flex-1 flex items-center justify-center gap-2 px-4 py-3 text-sm font-medium transition-colors ${
                  activeTab === tab.id
                    ? 'text-primary border-b-2 border-primary bg-blue-50'
                    : 'text-gray-600 hover:text-gray-900 hover:bg-gray-50'
                }`}
              >
                <Icon className="w-4 h-4" />
                <span>{tab.label}</span>
              </button>
            )
          })}
        </div>
      </div>

      {/* Tab Content */}
      <div className="flex-1 overflow-hidden">
        {activeTab === 'tasks' && (
          <TasksPanel 
            tasks={tasks} 
            filter={filter}
            contextReason={contextReason}
            onTasksChange={onTasksChange}
            onAddReference={onAddReference}
            onOpenDetail={onOpenDetail}
          />
        )}
        
        {activeTab === 'events' && (
          <CalendarPanel 
            events={events} 
            tasks={tasks}
            filter={filter}
            onEventsChange={onEventsChange}
            onTasksChange={onTasksChange}
            onFilterChange={onFilterChange}
            onAddReference={onAddReference}
            onOpenDetail={onOpenDetail}
          />
        )}
        
        {activeTab === 'mindmaps' && (
          <MindmapsPanel 
            onAddReference={onAddReference}
            onOpenDetail={onOpenDetail}
          />
        )}
        
        {activeTab === 'objects' && (
          <ObjectsPanel 
            onAddReference={onAddReference}
            onOpenDetail={onOpenDetail}
          />
        )}
        
        {activeTab === 'map' && (
          <MapPanel 
            tasks={tasks}
            events={events}
          />
        )}
      </div>
    </div>
  )
}

