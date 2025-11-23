import { useState, useEffect } from 'react';
import { rekenmuurApi } from '../../services/api';
import RekenmuurBlock from './RekenmuurBlock';
import type { RekenmuurVisualization } from '../../types';

interface RekenmuurProps {
  studentId: number;
  onBlockClick?: (blok: any) => void;
}

export default function Rekenmuur({ studentId, onBlockClick }: RekenmuurProps) {
  const [rekenmuur, setRekenmuur] = useState<RekenmuurVisualization | null>(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [selectedFase, setSelectedFase] = useState<string | null>(null);

  useEffect(() => {
    loadRekenmuur();
  }, [studentId]);

  const loadRekenmuur = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await rekenmuurApi.getStudentRekenmuur(studentId);
      setRekenmuur(response.data);
    } catch (err: any) {
      setError(err.message || 'Fout bij laden rekenmuur');
      console.error('Error loading rekenmuur:', err);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg">Rekenmuur laden...</div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="bg-red-50 border border-red-200 rounded-lg p-4">
        <p className="text-red-800">Error: {error}</p>
        <button
          onClick={loadRekenmuur}
          className="mt-2 px-4 py-2 bg-red-600 text-white rounded hover:bg-red-700"
        >
          Opnieuw proberen
        </button>
      </div>
    );
  }

  if (!rekenmuur) {
    return <div>Geen rekenmuur data beschikbaar</div>;
  }

  // Group blocks by fase
  const blocksByFase: Record<string, typeof rekenmuur.blokken> = {};
  rekenmuur.blokken.forEach(blok => {
    if (!blocksByFase[blok.fase]) {
      blocksByFase[blok.fase] = [];
    }
    blocksByFase[blok.fase].push(blok);
  });

  const fases = ['fase_1a', 'fase_1b', 'fase_2', 'fase_3'];

  const getFaseTitle = (fase: string) => {
    switch (fase) {
      case 'fase_1a':
        return 'Fase 1A - Groep 3';
      case 'fase_1b':
        return 'Fase 1B - Groep 4';
      case 'fase_2':
        return 'Fase 2 - Groep 5';
      case 'fase_3':
        return 'Fase 3 - Groep 6-8';
      default:
        return fase;
    }
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      <div className="mb-6">
        <h1 className="text-3xl font-bold mb-2">Rekenmuur - {rekenmuur.leerling_naam}</h1>
        
        {/* Statistics */}
        <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mt-4">
          <div className="bg-green-50 border border-green-200 rounded-lg p-4">
            <div className="text-2xl font-bold text-green-700">{rekenmuur.totaal_geautomatiseerd}</div>
            <div className="text-sm text-green-600">Geautomatiseerd</div>
          </div>
          <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
            <div className="text-2xl font-bold text-yellow-700">{rekenmuur.totaal_in_progress}</div>
            <div className="text-sm text-yellow-600">In Progress</div>
          </div>
          <div className="bg-red-50 border border-red-200 rounded-lg p-4">
            <div className="text-2xl font-bold text-red-700">{rekenmuur.totaal_nog_niet_begonnen}</div>
            <div className="text-sm text-red-600">Nog Niet Begonnen</div>
          </div>
          <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
            <div className="text-2xl font-bold text-blue-700">{rekenmuur.totaal_blokken}</div>
            <div className="text-sm text-blue-600">Totaal Blokken</div>
          </div>
        </div>
      </div>

      {/* Fase Progressie */}
      {rekenmuur.fase_progressie && Object.keys(rekenmuur.fase_progressie).length > 0 && (
        <div className="mb-6 bg-white border rounded-lg p-4">
          <h2 className="text-xl font-bold mb-4">Fase Progressie</h2>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            {Object.entries(rekenmuur.fase_progressie).map(([fase, progress]) => (
              <div key={fase} className="border rounded-lg p-3">
                <div className="font-semibold mb-2">{getFaseTitle(fase)}</div>
                <div className="text-sm text-gray-600 mb-2">
                  {progress.geautomatiseerd} / {progress.totaal} geautomatiseerd
                </div>
                <div className="w-full bg-gray-200 rounded-full h-2">
                  <div
                    className="bg-green-500 h-2 rounded-full transition-all"
                    style={{ width: `${progress.percentage * 100}%` }}
                  />
                </div>
                <div className="text-xs text-gray-500 mt-1">
                  {Math.round(progress.percentage * 100)}%
                </div>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Fase Filter */}
      <div className="mb-4 flex gap-2 flex-wrap">
        <button
          onClick={() => setSelectedFase(null)}
          className={`px-4 py-2 rounded ${
            selectedFase === null
              ? 'bg-blue-600 text-white'
              : 'bg-gray-200 hover:bg-gray-300'
          }`}
        >
          Alle Fases
        </button>
        {fases.map(fase => (
          <button
            key={fase}
            onClick={() => setSelectedFase(fase)}
            className={`px-4 py-2 rounded ${
              selectedFase === fase
                ? 'bg-blue-600 text-white'
                : 'bg-gray-200 hover:bg-gray-300'
            }`}
          >
            {getFaseTitle(fase)}
          </button>
        ))}
      </div>

      {/* Rekenmuur Blocks */}
      <div className="space-y-6">
        {fases
          .filter(fase => !selectedFase || selectedFase === fase)
          .map(fase => {
            const blocks = blocksByFase[fase] || [];
            if (blocks.length === 0) return null;

            return (
              <div key={fase} className="bg-white border rounded-lg p-6">
                <h2 className="text-2xl font-bold mb-4">{getFaseTitle(fase)}</h2>
                <div className="grid grid-cols-2 md:grid-cols-3 lg:grid-cols-4 xl:grid-cols-5 gap-4">
                  {blocks.map(blok => (
                    <RekenmuurBlock
                      key={blok.id}
                      blok={blok}
                      onBlockClick={onBlockClick}
                    />
                  ))}
                </div>
              </div>
            );
          })}
      </div>
    </div>
  );
}
