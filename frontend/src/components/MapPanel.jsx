import { MapPin } from 'lucide-react'

export default function MapPanel({ tasks, events }) {
  return (
    <div className="h-full flex flex-col items-center justify-center p-8 text-gray-500">
      <MapPin className="w-16 h-16 mb-4 text-gray-300" />
      <h3 className="text-lg font-medium mb-2">Vue Carte</h3>
      <p className="text-sm text-center max-w-md">
        Cette fonctionnalité affichera bientôt une carte interactive avec :
      </p>
      <ul className="text-sm mt-4 space-y-2">
        <li>📍 Vos lieux favoris</li>
        <li>📋 Tâches localisées</li>
        <li>📅 Événements à venir</li>
        <li>🗺️ Visualisation géographique</li>
      </ul>
      <div className="mt-6 text-xs text-gray-400">
        <p>À venir prochainement...</p>
      </div>
    </div>
  )
}

