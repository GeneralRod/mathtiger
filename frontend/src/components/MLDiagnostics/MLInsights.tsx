import { useState, useEffect } from 'react';
import { mlDiagnosticsApi } from '../../services/api';

interface MLInsightsProps {
  studentId: number;
}

export default function MLInsights({ studentId }: MLInsightsProps) {
  const [predictions, setPredictions] = useState<any[]>([]);
  const [loading, setLoading] = useState(false);
  const [analyzing, setAnalyzing] = useState(false);

  useEffect(() => {
    loadPredictions();
  }, [studentId]);

  const loadPredictions = async () => {
    try {
      setLoading(true);
      const response = await mlDiagnosticsApi.getPredictions(studentId, true);
      setPredictions(response.data.predictions || []);
    } catch (error) {
      console.error('Error loading predictions:', error);
    } finally {
      setLoading(false);
    }
  };

  const runAnalysis = async () => {
    try {
      setAnalyzing(true);
      await mlDiagnosticsApi.analyzeStudent(studentId);
      await loadPredictions(); // Reload after analysis
    } catch (error) {
      console.error('Error running analysis:', error);
    } finally {
      setAnalyzing(false);
    }
  };

  const getPredictionColor = (type: string) => {
    switch (type) {
      case 'dyscalculie_verdacht':
        return 'bg-red-50 border-red-300';
      case 'werkgeheugen_overload':
        return 'bg-orange-50 border-orange-300';
      case 'strategie_fout':
        return 'bg-yellow-50 border-yellow-300';
      case 'retention_risk':
        return 'bg-purple-50 border-purple-300';
      case 'getalbegrip_gap':
        return 'bg-blue-50 border-blue-300';
      default:
        return 'bg-gray-50 border-gray-300';
    }
  };

  const getPredictionLabel = (type: string) => {
    switch (type) {
      case 'dyscalculie_verdacht':
        return 'Dyscalculie Verdacht';
      case 'werkgeheugen_overload':
        return 'Werkgeheugen Overload';
      case 'strategie_fout':
        return 'Strategie Fout';
      case 'retention_risk':
        return 'Retention Risico';
      case 'getalbegrip_gap':
        return 'Getalbegrip Gap';
      default:
        return type;
    }
  };

  if (loading) {
    return <div className="text-center py-4">Laden...</div>;
  }

  return (
    <div className="max-w-4xl mx-auto p-6">
      <div className="flex justify-between items-center mb-6">
        <h2 className="text-2xl font-bold">ML Diagnostiek Insights</h2>
        <button
          onClick={runAnalysis}
          disabled={analyzing}
          className="bg-blue-600 text-white px-4 py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
        >
          {analyzing ? 'Analyseren...' : 'Nieuwe Analyse Uitvoeren'}
        </button>
      </div>

      {predictions.length === 0 ? (
        <div className="bg-gray-50 border border-gray-200 rounded-lg p-8 text-center">
          <p className="text-gray-600 mb-4">Geen ML predictions beschikbaar</p>
          <button
            onClick={runAnalysis}
            disabled={analyzing}
            className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700"
          >
            Start Analyse
          </button>
        </div>
      ) : (
        <div className="space-y-4">
          {predictions.map((prediction) => (
            <div
              key={prediction.id}
              className={`border-2 rounded-lg p-6 ${getPredictionColor(prediction.type)}`}
            >
              <div className="flex justify-between items-start mb-4">
                <div>
                  <h3 className="text-xl font-bold mb-2">
                    {getPredictionLabel(prediction.type)}
                  </h3>
                  <div className="flex items-center gap-2">
                    <span className="text-sm font-semibold">Confidence:</span>
                    <div className="w-32 bg-gray-200 rounded-full h-2">
                      <div
                        className="bg-blue-500 h-2 rounded-full"
                        style={{ width: `${prediction.confidence_score * 100}%` }}
                      />
                    </div>
                    <span className="text-sm">
                      {Math.round(prediction.confidence_score * 100)}%
                    </span>
                  </div>
                </div>
                {prediction.is_geverifieerd && (
                  <span className="text-xs bg-green-100 text-green-800 px-2 py-1 rounded">
                    ✓ Geverifieerd
                  </span>
                )}
              </div>

              {prediction.aanbevolen_interventie && (
                <div className="mb-4 p-3 bg-white rounded border-l-4 border-blue-500">
                  <p className="text-sm font-semibold mb-1">Aanbeveling:</p>
                  <p className="text-sm">{prediction.aanbevolen_interventie}</p>
                </div>
              )}

              {prediction.prediction_value && (
                <div className="text-xs text-gray-600">
                  <details>
                    <summary className="cursor-pointer font-semibold">Details</summary>
                    <pre className="mt-2 p-2 bg-white rounded text-xs overflow-auto">
                      {JSON.stringify(prediction.prediction_value, null, 2)}
                    </pre>
                  </details>
                </div>
              )}

              <div className="mt-4 text-xs text-gray-500">
                Aangemaakt: {new Date(prediction.aangemaakt_op).toLocaleString('nl-NL')}
              </div>
            </div>
          ))}
        </div>
      )}
    </div>
  );
}

