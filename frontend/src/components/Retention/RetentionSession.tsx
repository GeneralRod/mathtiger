import { useState, useEffect } from 'react';
import { retentionApi } from '../../services/api';
import StudentExercise from '../StudentExercise/StudentExercise';

interface RetentionSessionProps {
  studentId: number;
}

export default function RetentionSession({ studentId }: RetentionSessionProps) {
  const [maintenanceNeeded, setMaintenanceNeeded] = useState<any[]>([]);
  const [retentionRisk, setRetentionRisk] = useState<any>(null);
  const [schedule, setSchedule] = useState<any>(null);
  const [loading, setLoading] = useState(true);
  const [activeSession, setActiveSession] = useState(false);
  const [sessionExercises, setSessionExercises] = useState<any[]>([]);

  useEffect(() => {
    loadData();
  }, [studentId]);

  const loadData = async () => {
    try {
      setLoading(true);
      const [maintenanceRes, riskRes, scheduleRes] = await Promise.all([
        retentionApi.getMaintenanceNeeded(studentId),
        retentionApi.getRetentionRisk(studentId),
        retentionApi.getMaintenanceSchedule(studentId)
      ]);
      
      setMaintenanceNeeded(maintenanceRes.data.onderhoud_nodig || []);
      setRetentionRisk(riskRes.data);
      setSchedule(scheduleRes.data);
    } catch (error) {
      console.error('Error loading retention data:', error);
    } finally {
      setLoading(false);
    }
  };

  const startMaintenanceSession = async () => {
    try {
      const response = await retentionApi.getMaintenanceSession(studentId, 5);
      setSessionExercises(response.data.oefeningen || []);
      setActiveSession(true);
    } catch (error) {
      console.error('Error starting maintenance session:', error);
    }
  };

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="text-lg">Laden...</div>
      </div>
    );
  }

  if (activeSession && sessionExercises.length > 0) {
    return (
      <div className="max-w-4xl mx-auto p-6">
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-6 mb-6">
          <h2 className="text-2xl font-bold mb-2">Onderhoudssessie</h2>
          <p className="text-gray-700">
            Je oefent nu op {sessionExercises.length} geautomatiseerde doelen die onderhoud nodig hebben.
          </p>
        </div>
        <StudentExercise studentId={studentId} />
      </div>
    );
  }

  return (
    <div className="max-w-7xl mx-auto p-6">
      <h1 className="text-3xl font-bold mb-6">Onderhoud & Retention</h1>

      {/* Retention Risk Overview */}
      {retentionRisk && (
        <div className="mb-6 bg-white border rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">Retention Risico</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="bg-red-50 border border-red-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-red-700">{retentionRisk.high_risk?.length || 0}</div>
              <div className="text-sm text-red-600">Hoog Risico</div>
              <div className="text-xs text-gray-600 mt-2">
                {retentionRisk.high_risk?.length > 0 && (
                  <div>
                    {retentionRisk.high_risk.slice(0, 3).map((item: any) => (
                      <div key={item.template_id}>• {item.template_naam}</div>
                    ))}
                  </div>
                )}
              </div>
            </div>
            <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-yellow-700">{retentionRisk.medium_risk?.length || 0}</div>
              <div className="text-sm text-yellow-600">Medium Risico</div>
            </div>
            <div className="bg-green-50 border border-green-200 rounded-lg p-4">
              <div className="text-2xl font-bold text-green-700">{retentionRisk.low_risk?.length || 0}</div>
              <div className="text-sm text-green-600">Laag Risico</div>
            </div>
          </div>
        </div>
      )}

      {/* Maintenance Needed */}
      <div className="mb-6 bg-white border rounded-lg p-6">
        <div className="flex justify-between items-center mb-4">
          <h2 className="text-2xl font-bold">Onderhoud Nodig</h2>
          {maintenanceNeeded.length > 0 && (
            <button
              onClick={startMaintenanceSession}
              className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
            >
              Start Onderhoudssessie
            </button>
          )}
        </div>
        
        {maintenanceNeeded.length === 0 ? (
          <div className="text-center py-8 text-gray-500">
            <p className="text-lg">Geen onderhoud nodig! 🎉</p>
            <p className="text-sm mt-2">Alle geautomatiseerde doelen zijn up-to-date.</p>
          </div>
        ) : (
          <div className="space-y-3">
            {maintenanceNeeded.map((item) => (
              <div
                key={item.template_id}
                className={`border-2 rounded-lg p-4 ${
                  item.prioriteit >= 80
                    ? 'bg-red-50 border-red-300'
                    : item.prioriteit >= 50
                    ? 'bg-yellow-50 border-yellow-300'
                    : 'bg-blue-50 border-blue-300'
                }`}
              >
                <div className="flex justify-between items-start">
                  <div>
                    <h3 className="font-bold text-lg">{item.template_naam}</h3>
                    <p className="text-sm text-gray-600">{item.reden}</p>
                    <p className="text-xs text-gray-500 mt-1">
                      {item.dagen_sinds_laatste_onderhoud} dagen geleden onderhouden
                    </p>
                  </div>
                  <div className="text-right">
                    <div className="text-sm font-semibold">Prioriteit</div>
                    <div className="text-2xl font-bold">{item.prioriteit}</div>
                  </div>
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Maintenance Schedule */}
      {schedule && schedule.schedule && (
        <div className="bg-white border rounded-lg p-6">
          <h2 className="text-2xl font-bold mb-4">Onderhoudsschema</h2>
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div>
              <h3 className="font-bold mb-2">Deze Week</h3>
              <div className="space-y-1">
                {schedule.schedule.deze_week?.map((item: any) => (
                  <div key={item.template_id} className="text-sm">• {item.template_naam}</div>
                ))}
                {(!schedule.schedule.deze_week || schedule.schedule.deze_week.length === 0) && (
                  <div className="text-sm text-gray-400">Geen</div>
                )}
              </div>
            </div>
            <div>
              <h3 className="font-bold mb-2">Volgende Week</h3>
              <div className="space-y-1">
                {schedule.schedule.volgende_week?.map((item: any) => (
                  <div key={item.template_id} className="text-sm">• {item.template_naam}</div>
                ))}
                {(!schedule.schedule.volgende_week || schedule.schedule.volgende_week.length === 0) && (
                  <div className="text-sm text-gray-400">Geen</div>
                )}
              </div>
            </div>
            <div>
              <h3 className="font-bold mb-2">Deze Maand</h3>
              <div className="space-y-1">
                {schedule.schedule.deze_maand?.map((item: any) => (
                  <div key={item.template_id} className="text-sm">• {item.template_naam}</div>
                ))}
                {(!schedule.schedule.deze_maand || schedule.schedule.deze_maand.length === 0) && (
                  <div className="text-sm text-gray-400">Geen</div>
                )}
              </div>
            </div>
          </div>
          <div className="mt-4 p-3 bg-blue-50 rounded">
            <p className="text-sm text-blue-800">
              <strong>Aanbeveling:</strong> {schedule.aanbevolen_frequentie}
            </p>
          </div>
        </div>
      )}
    </div>
  );
}
