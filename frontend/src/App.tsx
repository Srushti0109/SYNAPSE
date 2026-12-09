import { useState } from 'react';
import { CodexDashboard } from './components/CodexDashboard';
import { OrchestraFlow } from './components/OrchestraFlow';
import { ActionModeId, buildOrchestraContext, OrchestraRunContext } from './utils/promptAnalyzer';

export function App() {
  const [view, setView] = useState<'codex' | 'orchestra'>('codex');
  const [runContext, setRunContext] = useState<OrchestraRunContext | null>(null);

  const handleSubmitPrompt = (prompt: string, mode: ActionModeId, space: string) => {
    const context = buildOrchestraContext(prompt, mode, space);
    setRunContext(context);
    setView('orchestra');
  };

  if (view === 'orchestra' && runContext) {
    return (
      <OrchestraFlow
        context={runContext}
        onBackToCodex={() => setView('codex')}
      />
    );
  }

  return (
    <CodexDashboard
      initialPrompt={runContext?.prompt ?? ''}
      onSubmitPrompt={handleSubmitPrompt}
      hasPreviousRun={runContext !== null}
      onOpenPreviousRun={() => setView('orchestra')}
    />
  );
}

export default App;
