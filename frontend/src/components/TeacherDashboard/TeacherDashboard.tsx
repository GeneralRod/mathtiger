import { useState, useEffect } from 'react';
import { teacherDashboardApi } from '../../services/api';

interface TeacherDashboardProps {
  classId: number;
}

interface HelpNeededStudent {
  leerling_id: number;
  leerling_naam: string;
  probleem: string;
  details: string;
  prioriteit: string;
  suggestie: string;
}

interface ProgressStatus {
  goed_op_weg: { aantal: number; leerlingen: any[] };
  iets_achter: { aantal: number; leerlingen: any[] };
  aanzienlijk_achter: { aantal: number; leerlingen: any[] };
}

export default function TeacherDashboard({ classId }: TeacherDashboardProps) {
  const [activeView, setActiveView] = useState<'help' | 'progress' | 'week' | 'trends'>('help');
  const [helpNeeded, setHelpNeeded] = useState<HelpNeededStudent[]>([]);
  const [progressStatus, setProgressStatus] = useState<ProgressStatus | null>(null);
  const [weekProgress, setWeekProgress] = useState<any>(null);
  const [isLoading, setIsLoading] = useState(false);

  useEffect(() => {
    loadData();
  }, [classId, activeView]);

  const loadData = async () => {
    setIsLoading(true);
    try {
      if (activeView === 'help') {
        const response = await teacherDashboardApi.getHelpNeeded(classId);
        setHelpNeeded(response.data.leerlingen || []);
      } else if (activeView === 'progress') {
        const response = await teacherDashboardApi.getProgressStatus(classId);
        setProgressStatus(response.data);
      } else if (activeView === 'week') {
        const response = await teacherDashboardApi.getWeekProgress(classId);
        setWeekProgress(response.data);
      }
    } catch (error) {
      console.error('Error loading data:', error);
    } finally {
      setIsLoading(false);
    }
  };

  const getPriorityColor = (prioriteit: string) => {
    switch (prioriteit) {
      case 'hoog':
        return 'bg-red-100 border-red-500';
      case 'medium':
        return 'bg-yellow-100 border-yellow-500';
      case 'laag':
        return 'bg-blue-100 border-blue-500';
      default:
        return 'bg-gray-100 border-gray-500';
    }
  };

  return (
    <div className="max-w-7xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Leerkracht Dashboard</h1>

      {/* View selector */}
      <div className="mb-6 flex gap-2">
        <button
          onClick={() => setActiveView('help')}
          className={`px-4 py-2 rounded ${
            activeView === 'help' ? 'bg-blue-600 text-white' : 'bg-gray-200'
          }`}
        >
          Wie Heeft Hulp Nodig?
        </button>
        <button
          onClick={() => setActiveView('progress')}
          className={`px-4 py-2 rounded ${
            activeView === 'progress' ? 'bg-blue-600 text-white' : 'bg-gray-200'
          }`}
        >
          Wie Zit Op Schema?
        </button>
        <button
          onClick={() => setActiveView('week')}
          className={`px-4 py-2 rounded ${
            activeView === 'week' ? 'bg-blue-600 text-white' : 'bg-gray-200'
          }`}
        >
          Voortgang Deze Week
        </button>
      </div>

      {isLoading ? (
        <div className="text-center p-8">Laden...</div>
      ) : (
        <>
          {/* Help Needed View */}
          {activeView === 'help' && (
            <div className="space-y-4">
              <h2 className="text-2xl font-bold mb-4">
                Wie Heeft Hulp Nodig? (Vandaag)
              </h2>
              {helpNeeded.length === 0 ? (
                <div className="bg-green-50 border border-green-200 rounded-lg p-6 text-center">
                  <p className="text-green-800">Alle leerlingen zitten goed op schema! 🎉</p>
                </div>
              ) : (
                <div className="space-y-3">
                  {helpNeeded.map((student) => (
                    <div
                      key={student.leerling_id}
                      className={`border-2 rounded-lg p-4 ${getPriorityColor(student.prioriteit)}`}
                    >
                      <div className="flex justify-between items-start mb-2">
                        <h3 className="font-bold text-lg">{student.leerling_naam}</h3>
                        <span className="text-sm font-semibold uppercase">{student.prioriteit}</span>
                      </div>
                      <div className="mb-2">
                        <strong>Probleem:</strong> {student.probleem}
                      </div>
                      <div className="mb-2 text-sm text-gray-700">{student.details}</div>
                      <div className="mt-3 p-2 bg-white rounded">
                        <strong>Suggestie:</strong> {student.suggestie}
                      </div>
                    </div>
                  ))}
                </div>
              )}
            </div>
          )}

          {/* Progress Status View */}
          {activeView === 'progress' && progressStatus && (
            <div className="space-y-6">
              <h2 className="text-2xl font-bold">Wie Zit Op Schema?</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-green-50 border-2 border-green-500 rounded-lg p-4">
                  <h3 className="font-bold text-lg mb-2">✅ Goed Op Weg</h3>
                  <div className="text-3xl font-bold mb-2">{progressStatus.goed_op_weg.aantal}</div>
                  <div className="text-sm text-gray-600">leerlingen</div>
                </div>

                <div className="bg-yellow-50 border-2 border-yellow-500 rounded-lg p-4">
                  <h3 className="font-bold text-lg mb-2">⚠️ Iets Achter</h3>
                  <div className="text-3xl font-bold mb-2">{progressStatus.iets_achter.aantal}</div>
                  <div className="text-sm text-gray-600">leerlingen</div>
                </div>

                <div className="bg-red-50 border-2 border-red-500 rounded-lg p-4">
                  <h3 className="font-bold text-lg mb-2">🚨 Aanzienlijk Achter</h3>
                  <div className="text-3xl font-bold mb-2">{progressStatus.aanzienlijk_achter.aantal}</div>
                  <div className="text-sm text-gray-600">leerlingen</div>
                </div>
              </div>

              <div className="space-y-4">
                {progressStatus.goed_op_weg.leerlingen.length > 0 && (
                  <div>
                    <h3 className="font-bold mb-2">Goed Op Weg:</h3>
                    <div className="grid grid-cols-2 md:grid-cols-4 gap-2">
                      {progressStatus.goed_op_weg.leerlingen.map((l: any) => (
                        <div key={l.leerling_id} className="bg-green-100 p-2 rounded text-sm">
                          {l.leerling_naam} ({Math.round(l.percentage * 100)}%)
                        </div>
                      ))}
                    </div>
                  </div>
                )}
              </div>
            </div>
          )}

          {/* Week Progress View */}
          {activeView === 'week' && weekProgress && (
            <div className="space-y-6">
              <h2 className="text-2xl font-bold">Voortgang Deze Week</h2>
              
              <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                <div className="bg-white border rounded-lg p-4">
                  <h3 className="font-bold mb-2">Gemiddelde Snelheid</h3>
                  <div className="text-3xl font-bold">{weekProgress.groepsgemiddelde_snelheid}s</div>
                </div>

                <div className="bg-white border rounded-lg p-4">
                  <h3 className="font-bold mb-2">Gemiddelde Juistheid</h3>
                  <div className="text-3xl font-bold">
                    {Math.round(weekProgress.groepsgemiddelde_juistheid * 100)}%
                  </div>
                </div>

                <div className="bg-white border rounded-lg p-4">
                  <h3 className="font-bold mb-2">Totaal Oefeningen</h3>
                  <div className="text-3xl font-bold">{weekProgress.totaal_oefeningen}</div>
                </div>
              </div>

              {weekProgress.verdeling && Object.keys(weekProgress.verdeling).length > 0 && (
                <div className="bg-white border rounded-lg p-4">
                  <h3 className="font-bold mb-4">Verdeling per Status</h3>
                  <div className="space-y-2">
                    {Object.entries(weekProgress.verdeling).map(([status, count]: [string, any]) => (
                      <div key={status} className="flex justify-between">
                        <span className="capitalize">{status}:</span>
                        <span className="font-bold">{count}</span>
                      </div>
                    ))}
                  </div>
                </div>
              )}
            </div>
          )}
        </>
      )}
    </div>
  );
}

