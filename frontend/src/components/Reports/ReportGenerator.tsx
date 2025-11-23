import { useState } from 'react';
import { reportsApi } from '../../services/api';

interface ReportGeneratorProps {
  studentId: number;
}

export default function ReportGenerator({ studentId }: ReportGeneratorProps) {
  const [reportType, setReportType] = useState<string>('parent');
  const [report, setReport] = useState<any>(null);
  const [loading, setLoading] = useState(false);

  const generateReport = async () => {
    try {
      setLoading(true);
      let response;
      
      switch (reportType) {
        case 'parent':
          response = await reportsApi.generateParentReport(studentId);
          break;
        case 'teacher-transfer':
          response = await reportsApi.generateTeacherTransferReport(studentId);
          break;
        case 'remedial-support':
          response = await reportsApi.generateRemedialSupportReport(studentId);
          break;
        default:
          return;
      }
      
      setReport(response.data);
    } catch (error) {
      console.error('Error generating report:', error);
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = () => {
    if (!report) return;
    
    const dataStr = JSON.stringify(report, null, 2);
    const dataBlob = new Blob([dataStr], { type: 'application/json' });
    const url = URL.createObjectURL(dataBlob);
    const link = document.createElement('a');
    link.href = url;
    link.download = `rapport_${reportType}_${studentId}_${new Date().toISOString().split('T')[0]}.json`;
    link.click();
  };

  return (
    <div className="max-w-4xl mx-auto p-6">
      <h2 className="text-2xl font-bold mb-6">Rapport Generator</h2>

      <div className="bg-white border rounded-lg p-6 mb-6">
        <div className="mb-4">
          <label className="block text-sm font-medium mb-2">Rapport Type</label>
          <select
            value={reportType}
            onChange={(e) => setReportType(e.target.value)}
            className="w-full border rounded-lg p-2"
          >
            <option value="parent">Ouder Rapport</option>
            <option value="teacher-transfer">Leerkracht Overdracht</option>
            <option value="remedial-support">Remedial Support</option>
          </select>
        </div>

        <button
          onClick={generateReport}
          disabled={loading}
          className="w-full bg-blue-600 text-white py-2 rounded-lg hover:bg-blue-700 disabled:bg-gray-400"
        >
          {loading ? 'Genereren...' : 'Genereer Rapport'}
        </button>
      </div>

      {report && (
        <div className="bg-white border rounded-lg p-6">
          <div className="flex justify-between items-center mb-4">
            <h3 className="text-xl font-bold">
              {report.rapport_type === 'ouder' && 'Ouder Rapport'}
              {report.rapport_type === 'leerkracht_overdracht' && 'Leerkracht Overdracht Rapport'}
              {report.rapport_type === 'remedial_support' && 'Remedial Support Rapport'}
            </h3>
            <button
              onClick={downloadReport}
              className="bg-green-600 text-white px-4 py-2 rounded-lg hover:bg-green-700"
            >
              Download JSON
            </button>
          </div>

          <div className="space-y-4">
            {report.rapport_type === 'ouder' && (
              <>
                <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                  <h4 className="font-bold mb-2">Wat kan je kind?</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm">
                    <li>{report.wat_kan_je_kind.geautomatiseerd} doelen geautomatiseerd</li>
                    <li>{report.wat_kan_je_kind.in_progress} doelen in progress</li>
                    <li>{Math.round(report.wat_kan_je_kind.rekenmuur_percentage)}% van rekenmuur voltooid</li>
                    {report.wat_kan_je_kind.diplomas.length > 0 && (
                      <li>{report.wat_kan_je_kind.diplomas.length} diploma's behaald</li>
                    )}
                  </ul>
                </div>

                <div className="bg-green-50 border border-green-200 rounded-lg p-4">
                  <h4 className="font-bold mb-2">Volgende Stappen</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm">
                    {report.volgende_stappen.map((stap: any, i: number) => (
                      <li key={i}>{stap.oefening} ({stap.fase})</li>
                    ))}
                  </ul>
                </div>

                <div className="bg-yellow-50 border border-yellow-200 rounded-lg p-4">
                  <h4 className="font-bold mb-2">Tips voor Thuis</h4>
                  <ul className="list-disc list-inside space-y-1 text-sm">
                    {report.tips_voor_thuis.map((tip: string, i: number) => (
                      <li key={i}>{tip}</li>
                    ))}
                  </ul>
                </div>
              </>
            )}

            {report.rapport_type === 'leerkracht_overdracht' && (
              <>
                <div className="bg-gray-50 border rounded-lg p-4">
                  <h4 className="font-bold mb-2">Rekenmuur Samenvatting</h4>
                  <p className="text-sm">
                    {report.rekenmuur_samenvatting.totaal_geautomatiseerd} / {report.rekenmuur_samenvatting.totaal_blokken} geautomatiseerd
                  </p>
                </div>

                {report.ml_insights && report.ml_insights.length > 0 && (
                  <div className="bg-blue-50 border border-blue-200 rounded-lg p-4">
                    <h4 className="font-bold mb-2">ML Insights</h4>
                    <ul className="list-disc list-inside space-y-1 text-sm">
                      {report.ml_insights.map((insight: any, i: number) => (
                        <li key={i}>
                          {insight.type}: {insight.aanbeveling}
                        </li>
                      ))}
                    </ul>
                  </div>
                )}
              </>
            )}

            {report.rapport_type === 'remedial_support' && (
              <>
                <div className="bg-red-50 border border-red-200 rounded-lg p-4">
                  <h4 className="font-bold mb-2">ML Diagnostiek</h4>
                  <div className="space-y-2 text-sm">
                    {report.ml_diagnostiek.map((pred: any, i: number) => (
                      <div key={i} className="bg-white p-2 rounded">
                        <strong>{pred.type}:</strong> {pred.aanbeveling} (confidence: {Math.round(pred.confidence_score * 100)}%)
                      </div>
                    ))}
                  </div>
                </div>
              </>
            )}

            <details className="mt-4">
              <summary className="cursor-pointer font-semibold">Volledige Rapport Data (JSON)</summary>
              <pre className="mt-2 p-4 bg-gray-100 rounded text-xs overflow-auto max-h-96">
                {JSON.stringify(report, null, 2)}
              </pre>
            </details>
          </div>
        </div>
      )}
    </div>
  );
}

