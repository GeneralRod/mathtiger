import { useState, useEffect } from 'react';
import { parentApi } from '../../services/api';

interface ParentDashboardProps {
  parentId: number;
}

export default function ParentDashboard({ parentId }: ParentDashboardProps) {
  const [dashboard, setDashboard] = useState<any>(null);
  const [selectedChild, setSelectedChild] = useState<number | null>(null);
  const [childProgress, setChildProgress] = useState<any>(null);
  const [tips, setTips] = useState<any[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadDashboard();
  }, [parentId]);

  useEffect(() => {
    if (selectedChild) {
      loadChildProgress();
      loadTips();
    }
  }, [selectedChild, parentId]);

  const loadDashboard = async () => {
    try {
      setLoading(true);
      const response = await parentApi.getDashboard(parentId);
      setDashboard(response.data);
      if (response.data.kinderen && response.data.kinderen.length > 0) {
        setSelectedChild(response.data.kinderen[0].leerling_id);
      }
    } catch (error) {
      console.error('Error loading dashboard:', error);
    } finally {
      setLoading(false);
    }
  };

  const loadChildProgress = async () => {
    if (!selectedChild) return;
    try {
      const response = await parentApi.getChildProgress(parentId, selectedChild);
      setChildProgress(response.data);
    } catch (error) {
      console.error('Error loading child progress:', error);
    }
  };

  const loadTips = async () => {
    if (!selectedChild) return;
    try {
      const response = await parentApi.getTipsForHome(parentId, selectedChild);
      setTips(response.data.tips || []);
    } catch (error) {
      console.error('Error loading tips:', error);
    }
  };

  if (loading) {
    return <div className="flex items-center justify-center h-64">Laden...</div>;
  }

  if (!dashboard) {
    return <div>Geen data beschikbaar</div>;
  }

  return (
    <div className="max-w-7xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Ouder Dashboard - {dashboard.ouder_naam}</h1>

      {/* Unread notifications */}
      {dashboard.ongelezen_notificaties > 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4 mb-6">
          <p className="text-blue-800">
            📬 Je hebt {dashboard.ongelezen_notificaties} nieuw(e) notificatie(s)
          </p>
        </div>
      )}

      {/* Children overview */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4 mb-6">
        {dashboard.kinderen.map((kind: any) => (
          <div
            key={kind.leerling_id}
            className={`border-2 rounded-lg p-4 cursor-pointer transition-all ${
              selectedChild === kind.leerling_id
                ? 'border-blue-500 bg-blue-50'
                : 'border-gray-200 hover:border-gray-300'
            }`}
            onClick={() => setSelectedChild(kind.leerling_id)}
          >
            <h3 className="text-xl font-bold mb-2">{kind.naam}</h3>
            <p className="text-sm text-gray-600 mb-3">Groep {kind.groep}</p>
            
            <div className="mb-2">
              <div className="flex justify-between text-sm mb-1">
                <span>Rekenmuur</span>
                <span className="font-bold">
                  {kind.rekenmuur.geautomatiseerd} / {kind.rekenmuur.totaal}
                </span>
              </div>
              <div className="w-full bg-gray-200 rounded-full h-2">
                <div
                  className="bg-green-500 h-2 rounded-full"
                  style={{ width: `${kind.rekenmuur.percentage}%` }}
                />
              </div>
            </div>

            {kind.recente_voortgang > 0 && (
              <p className="text-xs text-green-600 mt-2">
                +{kind.recente_voortgang} nieuwe doelen deze week
              </p>
            )}

            {kind.recente_diplomas.length > 0 && (
              <div className="mt-2">
                <p className="text-xs font-semibold">Recente diploma's:</p>
                {kind.recente_diplomas.map((d: any, i: number) => (
                  <span key={i} className="text-xs text-yellow-600">🏆 </span>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>

      {/* Selected child details */}
      {selectedChild && childProgress && (
        <div className="bg-white border rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">
            Gedetailleerde Voortgang - {childProgress.leerling_naam}
          </h2>

          {/* Summary */}
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mb-6">
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-green-700">
                {childProgress.samenvatting.geautomatiseerd}
              </div>
              <div className="text-sm text-green-600">Geautomatiseerd</div>
            </div>
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-yellow-700">
                {childProgress.samenvatting.in_progress}
              </div>
              <div className="text-sm text-yellow-600">In Progress</div>
            </div>
            <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-blue-700">
                {childProgress.samenvatting.totaal}
              </div>
              <div className="text-sm text-blue-600">Totaal Doelen</div>
            </div>
          </div>

          {/* Diplomas */}
          {childProgress.diplomas && childProgress.diplomas.length > 0 && (
            <div className="mb-6">
              <h3 className="text-xl font-bold mb-3">Behaalde Diploma's</h3>
              <div className="grid grid-cols-1 md:grid-cols-2 gap-3">
                {childProgress.diplomas.map((diploma: any) => (
                  <div
                    key={diploma.id}
                    className="border-2 border-yellow-400 rounded-lg p-3 bg-yellow-50"
                  >
                    <div className="text-lg font-bold">🏆 {diploma.type}</div>
                    <div className="text-xs text-gray-600 mt-1">
                      {new Date(diploma.behaald_op).toLocaleDateString('nl-NL')}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          )}

          {/* Tips for home */}
          {tips.length > 0 && (
            <div>
              <h3 className="text-xl font-bold mb-3">Tips voor Thuis Oefenen</h3>
              <div className="space-y-3">
                {tips.map((tip, index) => (
                  <div key={index} className="border rounded-lg p-4 bg-blue-50">
                    <h4 className="font-semibold mb-2">{tip.titel}</h4>
                    <p className="text-sm text-gray-700">{tip.tip}</p>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>
      )}
    </div>
  );
}

