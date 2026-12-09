export type ActionModeId = 'explore' | 'build' | 'review' | 'plan';

export interface OutputSourceItem {
  label: string;
  kind: 'doc' | 'chart';
}

export interface RunResult {
  prompt: string;
  demoNotice: string;
  mode: ActionModeId;
  space: string;
  docCount: number;
  topics: string;
  draftParagraph: string;
  decisionSummary: string;
  checklist: { id: string; label: string; checked: boolean }[];
  finalAnswer: string;
  keyFindings: [string, string, string];
  sources: [OutputSourceItem, OutputSourceItem, OutputSourceItem];
}

export type OrchestraRunContext = RunResult;

export const FIXED_DEMO_RESULT: Omit<RunResult, 'mode' | 'space'> = {
  prompt: 'Review the Q3 financial report and check every figure.',
  demoNotice: 'Demo output. It is not generated from your prompt.',
  docCount: 3,
  topics: 'Q3 Revenue, Operating Expenses, Margin Check',
  draftParagraph:
    'Q3 operating revenue reached $42.6M and operating expenses were $32.4M. A duplicate $1.2M marketing entry was found and removed. Operating margin is reported as 14.2%, while one check gives 13.8%. Cash includes $8.4M in restricted funds.',
  decisionSummary: 'Approved → Review checks',
  checklist: [
    { id: 'c1', label: 'Source figures checked', checked: true },
    { id: 'c2', label: 'Cross-check pending', checked: false },
  ],
  finalAnswer:
    'Q3 operating revenue reached $42.6M [VERIFIED]. Operating expenses were $32.4M [VERIFIED]. A duplicate $1.2M marketing entry was found and removed [VERIFIED]. Operating margin is reported as 14.2%, but one check gives 13.8% [UNVERIFIED]. Cash includes $8.4M in restricted funds [UNVERIFIED].',
  keyFindings: [
    'Revenue and expenses match their sources.',
    'One calculation error was caught and corrected: 125 x 24 = 2500, recalculated 3000.',
    'Two claims could not be verified.',
  ],
  sources: [
    { label: 'SEC Form 10-Q p.14', kind: 'doc' },
    { label: 'Earnings release Exhibit 99.1', kind: 'doc' },
    { label: 'CSV audit row 412', kind: 'chart' },
  ],
};

export function buildOrchestraContext(
  _rawPrompt: string,
  mode: ActionModeId,
  space: string,
): RunResult {
  return {
    ...FIXED_DEMO_RESULT,
    mode,
    space,
  };
}
