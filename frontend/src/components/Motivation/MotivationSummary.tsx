import { useState, useEffect } from 'react';
import { motivationApi } from '../../services/api';

interface MotivationSummaryProps {
  studentId: number;
}

export default function MotivationSummary({ studentId }: MotivationSummaryProps) {
  const [summary, setSummary] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadSummary();
  }, [studentId]);

  const loadSummary = async () => {
    try {
      setLoading(true);
      const response = await motivationApi.getStudentSummary(studentId);
      setSummary(response.data);
    } catch (error) {
      console.error('Error loading motivation summary:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-4">Laden...</div>;
  }

  if (!summary) {
    return <div>Geen data beschikbaar</div>;
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-6">Mijn Voortgang</h2>

      {/* Intrinsieke Motivatie - Rekenmuur Progress */}
      <div className="bg-white border rounded-lg p-6 mb-6">
        <h3 className="text-xl font-bold mb-4">Rekenmuur Progressie</h3>
        <div className="flex items-center gap-4">
          <div className="flex-1">
            <div className="flex justify-between mb-2">
              <span className="text-sm font-medium">Geautomatiseerd</span>
              <span className="text-sm font-bold">
                {summary.intrinsieke_motivatie.rekenmuur_progress.geautomatiseerd} / {summary.intrinsieke_motivatie.rekenmuur_progress.totaal}
              </span>
            </div>
            <div className="w-full bg-gray-200 rounded-full h-4">
              <div
                className="bg-green-500 h-4 rounded-full transition-all"
                style={{ width: `${summary.intrinsieke_motivatie.rekenmuur_progress.percentage}%` }}
              />
            </div>
            <div className="text-xs text-gray-500 mt-1">
              {Math.round(summary.intrinsieke_motivatie.rekenmuur_progress.percentage)}% voltooid
            </div>
          </div>
        </div>
        {summary.intrinsieke_motivatie.recente_verbeteringen > 0 && (
          <div className="mt-4 p-3 bg-green-50 rounded">
            <p className="text-sm text-green-800">
              🎉 {summary.intrinsieke_motivatie.recente_verbeteringen} nieuwe doelen geautomatiseerd deze week!
            </p>
          </div>
        )}
      </div>

      {/* Sociale Motivatie - Klas Challenge */}
      {summary.sociale_motivatie.klas_challenge && (
        <div className="bg-white border rounded-lg p-6 mb-6">
          <h3 className="text-xl font-bold mb-4">Klas Challenge</h3>
          <div className="mb-4">
            <h4 className="font-semibold text-lg">{summary.sociale_motivatie.klas_challenge.naam}</h4>
            <p className="text-sm text-gray-600 mt-2">
              {summary.sociale_motivatie.klas_challenge.huidig} / {summary.sociale_motivatie.klas_challenge.doel} oefeningen
            </p>
          </div>
          <div className="w-full bg-gray-200 rounded-full h-4">
            <div
              className="bg-blue-500 h-4 rounded-full transition-all"
              style={{ width: `${summary.sociale_motivatie.klas_challenge.progress}%` }}
            />
          </div>
          <div className="text-xs text-gray-500 mt-1">
            {Math.round(summary.sociale_motivatie.klas_challenge.progress)}% voltooid
          </div>
        </div>
      )}

      {/* Externe Motivatie - Diploma's */}
      <div className="bg-white border rounded-lg p-6 mb-6">
        <h3 className="text-xl font-bold mb-4">Mijn Diploma's</h3>
        {summary.externe_motivatie.diplomas.length === 0 ? (
          <p className="text-gray-500">Nog geen diploma's behaald. Blijf oefenen!</p>
        ) : (
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
            {summary.externe_motivatie.diplomas.map((diploma: any) => (
              <div key={diploma.id} className="border-2 border-yellow-400 rounded-lg p-4 bg-yellow-50">
                <div className="text-2xl mb-2">🏆</div>
                <div className="font-bold">{diploma.type}</div>
                <div className="text-sm text-gray-600 mt-1">
                  Behaald op {new Date(diploma.behaald_op).toLocaleDateString('nl-NL')}
                </div>
              </div>
            ))}
          </div>
        )}
      </div>

      {/* Leerkracht Berichten */}
      {summary.externe_motivatie.ongelezen_berichten > 0 && (
        <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
          <p className="text-blue-800">
            📬 Je hebt {summary.externe_motivatie.ongelezen_berichten} nieuw bericht(en) van je leerkracht!
          </p>
        </div>
      )}
    </div>
  );
}

