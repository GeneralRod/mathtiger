import React from 'react';

interface RekenmuurBlockProps {
  blok: {
    id: string;
    naam: string;
    fase: string;
    status: 'groen' | 'geel' | 'blauw' | 'oranje' | 'paars' | 'rood';
    percentage: number;
    volgorde: number;
    is_geautomatiseerd: boolean;
    laatste_oefening: string | null;
    persoonlijke_doeltijd: number | null;
    oefening_type: string;
  };
  onBlockClick?: (blok: any) => void;
}

export default function RekenmuurBlock({ blok, onBlockClick }: RekenmuurBlockProps) {
  const getStatusColor = (status: string) => {
    switch (status) {
      case 'groen':
        return 'bg-green-500 hover:bg-green-600';
      case 'geel':
        return 'bg-yellow-500 hover:bg-yellow-600';
      case 'blauw':
        return 'bg-blue-500 hover:bg-blue-600';
      case 'oranje':
        return 'bg-orange-500 hover:bg-orange-600';
      case 'paars':
        return 'bg-purple-500 hover:bg-purple-600';
      case 'rood':
        return 'bg-red-500 hover:bg-red-600';
      default:
        return 'bg-gray-400';
    }
  };

  const getStatusLabel = (status: string) => {
    switch (status) {
      case 'groen':
        return 'Geautomatiseerd';
      case 'geel':
        return 'Traag maar juist';
      case 'blauw':
        return 'Snel maar slordig';
      case 'oranje':
        return 'Traag en onnauwkeurig';
      case 'paars':
        return 'Werkgeheugen overbelast';
      case 'rood':
        return 'Nog niet begonnen';
      default:
        return status;
    }
  };

  const getFaseLabel = (fase: string) => {
    switch (fase) {
      case 'fase_1a':
        return 'Fase 1A (Groep 3)';
      case 'fase_1b':
        return 'Fase 1B (Groep 4)';
      case 'fase_2':
        return 'Fase 2 (Groep 5)';
      case 'fase_3':
        return 'Fase 3 (Groep 6-8)';
      default:
        return fase;
    }
  };

  return (
    <div
      className={`
        ${getStatusColor(blok.status)}
        text-white rounded-lg p-4 cursor-pointer transition-all
        transform hover:scale-105 shadow-md
        ${blok.is_geautomatiseerd ? 'ring-2 ring-green-300 ring-offset-2' : ''}
      `}
      onClick={() => onBlockClick?.(blok)}
      title={`${blok.naam} - ${getStatusLabel(blok.status)} - ${Math.round(blok.percentage * 100)}%`}
    >
      <div className="flex flex-col h-full">
        <div className="text-sm font-semibold mb-1">{blok.naam}</div>
        <div className="text-xs opacity-90 mb-2">{getFaseLabel(blok.fase)}</div>
        
        {/* Progress bar */}
        <div className="w-full bg-white bg-opacity-30 rounded-full h-2 mb-2">
          <div
            className="bg-white h-2 rounded-full transition-all"
            style={{ width: `${blok.percentage * 100}%` }}
          />
        </div>
        
        {/* Status indicator */}
        <div className="text-xs font-medium">
          {blok.is_geautomatiseerd ? '✓ Geautomatiseerd' : getStatusLabel(blok.status)}
        </div>
        
        {/* Personal target time */}
        {blok.persoonlijke_doeltijd && (
          <div className="text-xs opacity-75 mt-1">
            Doeltijd: {blok.persoonlijke_doeltijd.toFixed(1)}s
          </div>
        )}
      </div>
    </div>
  );
}
