import { useState, useEffect } from 'react';
import { motivationApi } from '../../services/api';

interface ClassChallengeProps {
  classId: number;
}

export default function ClassChallenge({ classId }: ClassChallengeProps) {
  const [challenge, setChallenge] = useState<any>(null);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    loadChallenge();
  }, [classId]);

  const loadChallenge = async () => {
    try {
      setLoading(true);
      const response = await motivationApi.getClassChallenge(classId);
      if (response.data.message) {
        setChallenge(null);
      } else {
        setChallenge(response.data);
      }
    } catch (error) {
      console.error('Error loading challenge:', error);
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return <div className="text-center py-4">Laden...</div>;
  }

  if (!challenge) {
    return (
      <div className="bg-white border rounded-lg p-6 text-center">
        <p className="text-gray-500">Geen actieve klas challenge</p>
      </div>
    );
  }

  return (
    <div className="bg-white border rounded-lg p-6">
      <h2 className="text-2xl font-bold mb-4">{challenge.naam}</h2>
      {challenge.beschrijving && (
        <p className="text-gray-700 mb-4">{challenge.beschrijving}</p>
      )}
      
      {challenge.thema && (
        <div className="mb-4">
          <span className="text-sm font-semibold">Thema: </span>
          <span className="text-sm">{challenge.thema}</span>
        </div>
      )}

      <div className="mb-4">
        <div className="flex justify-between mb-2">
          <span className="text-sm font-medium">Voortgang</span>
          <span className="text-sm font-bold">
            {challenge.huidige_aantal_oefeningen} / {challenge.doel_aantal_oefeningen}
          </span>
        </div>
        <div className="w-full bg-gray-200 rounded-full h-6">
          <div
            className="bg-blue-500 h-6 rounded-full transition-all flex items-center justify-center text-white text-xs font-bold"
            style={{ width: `${Math.min(100, challenge.progress_percentage)}%` }}
          >
            {Math.round(challenge.progress_percentage)}%
          </div>
        </div>
      </div>

      {challenge.beloning && (
        <div className="mt-4 p-3 bg-yellow-50 border border-yellow-200 rounded">
          <p className="text-sm font-semibold text-yellow-800">Beloning:</p>
          <p className="text-sm text-yellow-700">{challenge.beloning}</p>
        </div>
      )}

      <div className="mt-4 text-xs text-gray-500">
        {challenge.aantal_leerlingen} leerlingen werken mee aan deze challenge
      </div>
    </div>
  );
}

