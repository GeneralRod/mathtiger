// Math Automation Platform Types
export interface Student {
  id: number;
  naam: string;
  groep: number;
  klas_id: number | null;
  actief: boolean;
  persoonlijke_doeltijd_basis: number;
  leersnelheid_factor: number;
  heeft_werkgeheugen_issues: boolean;
  heeft_dyscalculie_verdacht: boolean;
  heeft_motorische_vertraging: boolean;
  heeft_taalbarriere: boolean;
  voorkeur_taal: string;
  voorkeur_input_type: string;
  aangemaakt_op: string;
  bijgewerkt_op: string | null;
}

export interface Exercise {
  id: number;
  template_id: number;
  leerling_id: number;
  vraag: string;
  correct_antwoord: number;
  alternatieve_antwoorden: number[] | null;
  visuele_ondersteuning: any | null;
  sessie_id: string | null;
  volgorde_in_sessie: number | null;
  aangemaakt_op: string;
}

export interface ExerciseResult {
  id: number;
  oefening_id: number;
  leerling_id: number;
  gegeven_antwoord: number | null;
  is_correct: boolean;
  reactietijd_seconden: number;
  snelheid_score: number | null;
  juistheid_score: number | null;
  diagnostische_status: 'groen' | 'geel' | 'blauw' | 'oranje' | 'paars' | 'rood' | null;
  fout_type: string | null;
  fout_analyse: any | null;
  sessie_id: string | null;
  aantal_items_in_sessie: number | null;
  aangemaakt_op: string;
}

export interface ExerciseSessionRequest {
  leerling_id: number;
  oefening_type?: string;
  aantal_oefeningen: number;
  sessie_lengte_minuten?: number;
}

export interface ExerciseAnswer {
  oefening_id: number;
  gegeven_antwoord: number;
  reactietijd_seconden: number;
}

export interface LearningPath {
  id: number;
  leerling_id: number;
  oefening_template_id: number;
  huidige_status: 'groen' | 'geel' | 'blauw' | 'oranje' | 'paars' | 'rood';
  fase: string;
  gemiddelde_snelheid: number | null;
  gemiddelde_juistheid: number | null;
  aantal_pogingen: number;
  aantal_correct: number;
  persoonlijke_doeltijd: number | null;
  is_geautomatiseerd: boolean;
  automatiseerd_op: string | null;
  laatste_oefening_op: string | null;
  onderhouds_frequentie: number;
  vereisten_gecontroleerd: boolean;
  vereisten_voldaan: boolean;
  aangemaakt_op: string;
  bijgewerkt_op: string | null;
}

export interface RekenmuurBlock {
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
}

export interface RekenmuurVisualization {
  leerling_id: number;
  leerling_naam?: string;
  blokken: RekenmuurBlock[];
  totaal_geautomatiseerd: number;
  totaal_in_progress: number;
  totaal_nog_niet_begonnen: number;
  totaal_blokken?: number;
  fase_progressie?: {
    [fase: string]: {
      totaal: number;
      geautomatiseerd: number;
      percentage: number;
      gemiddeld_per_leerling?: number;
    };
  };
}

