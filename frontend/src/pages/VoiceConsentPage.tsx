import { useEffect, useReducer } from 'react';
import { Link, useNavigate } from 'react-router-dom';
import { ArrowLeft, CheckCircle2, Loader2, Mic, ShieldAlert } from 'lucide-react';
import { Alert, AlertDescription, Badge, Button, Card } from '@/components/ui';
import { getStudentCompliance, submitVoiceConsent } from '@/api/voiceConsent';
import { useLanguage } from '@/contexts/LanguageContext';
import type { StudentComplianceRecord, RetentionPolicySummary } from '@/types/school';

type ConsentStatus = 'granted' | 'revoked' | 'unknown' | 'pending' | string;

type Translate = (key: string) => string;

function statusBadgeVariant(status: ConsentStatus): 'success' | 'destructive' | 'outline' {
  if (status === 'granted') return 'success';
  if (status === 'revoked') return 'destructive';
  return 'outline';
}

function statusLabel(status: ConsentStatus, t: Translate): string {
  if (status === 'granted') return t('compliance.voiceConsent.status.granted') || 'granted';
  if (status === 'revoked') return t('compliance.voiceConsent.status.revoked') || 'revoked';
  if (status === 'pending') return t('compliance.voiceConsent.status.pending') || 'pending';
  if (status === 'unknown') return t('compliance.voiceConsent.status.unknown') || 'unknown';
  return String(status);
}

function retentionSummaryText(policy: RetentionPolicySummary | undefined, t: Translate): string {
  if (!policy) return t('compliance.voiceConsent.retention.standardApplies') || 'Standard school retention policy applies.';
  const dayUnit = (days: number) =>
    days === 1
      ? (t('compliance.voiceConsent.retention.day') || 'day')
      : (t('compliance.voiceConsent.retention.days') || 'days');
  const parts: string[] = [];
  if (policy.rawAudioStorageAllowed) {
    const days = policy.rawAudioRetentionDays ?? 0;
    parts.push(
      (t('compliance.voiceConsent.retention.rawAudioKept') || 'Raw audio is kept for {days} {unit}, then deleted')
        .replace('{days}', String(days))
        .replace('{unit}', dayUnit(days)),
    );
  } else {
    parts.push(t('compliance.voiceConsent.retention.rawAudioNotStored') || 'Raw audio is not stored - only transcripts');
  }
  if (policy.transcriptRetentionDays) {
    parts.push(
      (t('compliance.voiceConsent.retention.transcriptsKept') || 'transcripts are kept for {days} {unit}')
        .replace('{days}', String(policy.transcriptRetentionDays))
        .replace('{unit}', dayUnit(policy.transcriptRetentionDays)),
    );
  }
  return parts.join('; ') + '.';
}

type VoiceConsentState = {
  compliance: StudentComplianceRecord | null;
  loading: boolean;
  submitting: 'granted' | 'revoked' | null;
  error: string | null;
  successFlash: boolean;
};

type VoiceConsentAction =
  | { type: 'load-success'; compliance: StudentComplianceRecord }
  | { type: 'load-error'; error: string }
  | { type: 'set-success-flash'; value: boolean }
  | { type: 'submit-start'; decision: 'granted' | 'revoked' }
  | { type: 'submit-success'; compliance: StudentComplianceRecord }
  | { type: 'submit-error'; error: string };

const initialVoiceConsentState: VoiceConsentState = {
  compliance: null,
  loading: true,
  submitting: null,
  error: null,
  successFlash: false,
};

function voiceConsentReducer(state: VoiceConsentState, action: VoiceConsentAction): VoiceConsentState {
  switch (action.type) {
    case 'load-success':
      return { ...state, compliance: action.compliance, loading: false };
    case 'load-error':
      return { ...state, error: action.error, loading: false };
    case 'set-success-flash':
      return { ...state, successFlash: action.value };
    case 'submit-start':
      return { ...state, submitting: action.decision, error: null };
    case 'submit-success':
      return { ...state, compliance: action.compliance, submitting: null, successFlash: true };
    case 'submit-error':
      return { ...state, error: action.error, submitting: null };
    default:
      return state;
  }
}

export function VoiceConsentPage() {
  const navigate = useNavigate();
  const { t } = useLanguage();
  const [state, dispatch] = useReducer(voiceConsentReducer, initialVoiceConsentState);
  const { compliance, loading, submitting, error, successFlash } = state;

  useEffect(() => {
    let active = true;
    (async () => {
      try {
        const record = await getStudentCompliance();
        if (active) dispatch({ type: 'load-success', compliance: record });
      } catch (err) {
        if (active) {
          dispatch({
            type: 'load-error',
            error:
              err instanceof Error
                ? err.message
                : (t('compliance.voiceConsent.loadError') || 'Could not load your compliance record.'),
          });
        }
      }
    })();
    return () => {
      active = false;
    };
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, []);

  useEffect(() => {
    if (!successFlash) return;
    const timer = window.setTimeout(() => dispatch({ type: 'set-success-flash', value: false }), 2500);
    return () => window.clearTimeout(timer);
  }, [successFlash]);

  const handleSubmit = async (decision: 'granted' | 'revoked') => {
    dispatch({ type: 'submit-start', decision });
    try {
      const next = await submitVoiceConsent(decision);
      dispatch({ type: 'submit-success', compliance: next });
    } catch (err) {
      dispatch({
        type: 'submit-error',
        error:
          err instanceof Error
            ? err.message
            : (t('compliance.voiceConsent.updateError') || 'Could not update your voice consent.'),
      });
    }
  };

  const currentStatus: ConsentStatus = compliance?.voiceConsentStatus || 'unknown';
  const guardianRevoked = compliance?.guardianConsentStatus === 'revoked';
  const retentionPolicy = compliance?.retentionPolicy;
  const retentionLabel =
    retentionPolicy?.label || (t('compliance.voiceConsent.retention.standardLabel') || 'Standard school retention');

  return (
    <div className="mx-auto max-w-2xl space-y-6 px-4 py-8">
      <div className="flex items-center gap-3">
        <Button
          variant="ghost"
          size="sm"
          onClick={() => navigate(-1)}
          aria-label={t('compliance.voiceConsent.goBack') || 'Go back'}
        >
          <ArrowLeft className="size-4" />
        </Button>
        <h1 className="text-2xl font-display font-bold text-foreground">
          {t('compliance.voiceConsent.title') || 'Voice practice consent'}
        </h1>
      </div>

      <Card className="border-3 border-foreground p-6 shadow-stamp">
        <div className="flex items-start gap-4">
          <div className="flex size-12 shrink-0 items-center justify-center rounded-2xl border-2 border-foreground bg-primary text-primary-foreground">
            <Mic size={24} strokeWidth={2.5} />
          </div>
          <div className="space-y-3">
            <p className="text-sm text-muted-foreground">
              {t('compliance.voiceConsent.intro1') ||
                "Voice practice lets you speak with the AI tutor in real time. Your audio is sent to OpenAI to transcribe what you say and generate the tutor's response. OpenAI does not use this data to train its models."}
            </p>
            <p className="text-sm text-muted-foreground">
              {t('compliance.voiceConsent.intro2') ||
                "If you don't consent, you can still complete assignments via text practice - typing with the AI tutor instead of speaking."}
            </p>
            <div className="flex items-center gap-2 pt-2">
              <span className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                {t('compliance.voiceConsent.yourStatus') || 'Your status'}
              </span>
              {loading ? (
                <Badge variant="outline">{t('compliance.voiceConsent.loading') || 'loading…'}</Badge>
              ) : (
                <Badge variant={statusBadgeVariant(currentStatus)}>{statusLabel(currentStatus, t)}</Badge>
              )}
            </div>
          </div>
        </div>
      </Card>

      <Card className="border-3 border-foreground p-6 shadow-stamp">
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <h2 className="text-sm font-semibold uppercase tracking-wide text-muted-foreground">
              {t('compliance.voiceConsent.retention.title') || 'Retention policy'}
            </h2>
            <Badge variant="outline">{retentionLabel}</Badge>
          </div>
          <p className="text-sm text-foreground/80">
            {loading
              ? (t('compliance.voiceConsent.retention.loading') || 'Loading retention details…')
              : retentionSummaryText(retentionPolicy, t)}
          </p>
          <p className="text-xs text-muted-foreground">
            <Link to="/compliance" className="underline">
              {t('compliance.voiceConsent.dataPolicy.link') || "See Lingual's full data policy"}
            </Link>
            {t('compliance.voiceConsent.dataPolicy.suffix') ||
              " for details on what is collected, how it's used, and how to request deletion."}
          </p>
        </div>
      </Card>

      {guardianRevoked ? (
        <Alert variant="destructive">
          <ShieldAlert className="size-4" />
          <AlertDescription>
            {t('compliance.voiceConsent.guardianRevoked') ||
              'Your guardian has revoked voice consent for your account. Voice practice is unavailable even if you grant consent. Contact your teacher if you think this is a mistake.'}
          </AlertDescription>
        </Alert>
      ) : null}

      {error ? (
        <Alert variant="destructive">
          <AlertDescription>{error}</AlertDescription>
        </Alert>
      ) : null}

      {successFlash ? (
        <Alert>
          <CheckCircle2 className="size-4" />
          <AlertDescription>
            {t('compliance.voiceConsent.saved') || 'Your voice consent choice was saved.'}
          </AlertDescription>
        </Alert>
      ) : null}

      <div className="flex flex-col gap-3 sm:flex-row">
        <Button
          className="flex-1"
          size="lg"
          disabled={submitting !== null || loading || currentStatus === 'granted'}
          onClick={() => handleSubmit('granted')}
        >
          {submitting === 'granted' ? <Loader2 className="mr-2 size-4 animate-spin" /> : null}
          {t('compliance.voiceConsent.consent') || 'I consent to voice practice'}
        </Button>
        <Button
          className="flex-1"
          variant="outline"
          size="lg"
          disabled={submitting !== null || loading || currentStatus !== 'granted'}
          onClick={() => handleSubmit('revoked')}
        >
          {submitting === 'revoked' ? <Loader2 className="mr-2 size-4 animate-spin" /> : null}
          {t('compliance.voiceConsent.withdraw') || 'Withdraw consent'}
        </Button>
      </div>

      <p className="text-xs text-muted-foreground">
        {t('compliance.voiceConsent.changeAnytime') || 'You can change this choice at any time.'}
      </p>
    </div>
  );
}
