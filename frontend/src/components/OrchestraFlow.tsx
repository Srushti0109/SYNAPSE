import React, { useEffect, useRef, useState } from 'react';
import {
  ArrowLeft,
  BarChart2,
  Bell,
  BrainCircuit,
  Check,
  ChevronDown,
  Copy,
  Database,
  FileEdit,
  FileText,
  Folder,
  GitFork,
  Globe,
  LayoutGrid,
  Link2,
  MoreHorizontal,
  PenLine,
  PieChart,
  RefreshCw,
  ScanLine,
  Search,
  Settings,
  X,
} from 'lucide-react';
import { OrchestraRunContext } from '../utils/promptAnalyzer';

interface OrchestraFlowProps {
  context: OrchestraRunContext;
  onBackToCodex: () => void;
}

type SourceChannel = 'scan' | 'dataset' | 'link' | 'globe' | 'docs';

interface SourceMeta {
  id: SourceChannel;
  label: string;
  line1: string;
  line2: string;
  topicsSuffix?: string;
}

const SOURCE_META: Record<SourceChannel, SourceMeta> = {
  scan: {
    id: 'scan',
    label: 'Demo data',
    line1: 'Scanning {count} sample files...',
    line2: 'Demo documents, links, and tables...',
  },
  dataset: {
    id: 'dataset',
    label: 'Sample table',
    line1: 'Loading 3 sample datasets...',
    line2: 'Reading offline demo records...',
    topicsSuffix: 'Demo data',
  },
  link: {
    id: 'link',
    label: 'Sample links',
    line1: 'Checking {count} sample links...',
    line2: 'Sample endpoints and citations...',
    topicsSuffix: 'Sample citations',
  },
  globe: {
    id: 'globe',
    label: 'Demo feed',
    line1: 'Indexing {count} sample articles...',
    line2: 'Demo market and competitor records...',
    topicsSuffix: 'Demo data',
  },
  docs: {
    id: 'docs',
    label: 'Doc archive',
    line1: 'Reading {count} sample PDFs...',
    line2: 'Extracting sample tables and briefs...',
    topicsSuffix: 'Sample briefs',
  },
};

const BAR_DATA = [
  { label: 'Q4', yellow: 38, gray: 18 },
  { label: 'Q2', yellow: 48, gray: 24 },
  { label: 'Q3', yellow: 54, gray: 22 },
  { label: 'Q1', yellow: 60, gray: 26 },
  { label: 'Q2', yellow: 50, gray: 20 },
  { label: 'Q3', yellow: 72, gray: 16 },
  { label: 'Q4', yellow: 64, gray: 14 },
];

const LINE_POINTS = [
  { x: 12, y: 40, label: 'Q4', value: '24' },
  { x: 38, y: 26, label: '120', value: '38' },
  { x: 64, y: 31, label: '126', value: '33' },
  { x: 90, y: 17, label: '128', value: '47' },
  { x: 116, y: 30, label: '128', value: '34' },
  { x: 142, y: 20, label: '124', value: '44' },
  { x: 168, y: 9, label: 'Q4', value: '56' },
];

const SIDEBAR_ITEMS = [
  { id: 'Dashboard', label: 'Dashboard', icon: LayoutGrid },
  { id: 'Projects', label: 'Projects', icon: Folder },
  { id: 'Agents (4)', label: 'Agents (4)', icon: GitFork },
  { id: 'Logs', label: 'Logs', icon: FileText },
  { id: 'Settings', label: 'Settings', icon: Settings },
] as const;

const STAGE_WIDTH = 1356;
const STAGE_HEIGHT = 486;

function renderAnswerWithBadges(text: string): React.ReactNode {
  const parts = text.split(/(\[VERIFIED\]|\[UNVERIFIED\])/g);
  return parts.map((part, idx) => {
    if (part === '[VERIFIED]') {
      return (
        <span
          key={idx}
          className="inline-flex items-center px-1.5 py-[1px] mx-0.5 rounded bg-[#0F352B] border border-[#34D399]/50 text-[8px] font-semibold tracking-wider text-[#34D399] uppercase align-middle"
        >
          VERIFIED
        </span>
      );
    }
    if (part === '[UNVERIFIED]') {
      return (
        <span
          key={idx}
          className="inline-flex items-center px-1.5 py-[1px] mx-0.5 rounded bg-[#362712] border border-[#FBBF24]/50 text-[8px] font-semibold tracking-wider text-[#FBBF24] uppercase align-middle"
        >
          UNVERIFIED
        </span>
      );
    }
    return <React.Fragment key={idx}>{part}</React.Fragment>;
  });
}

export const OrchestraFlow: React.FC<OrchestraFlowProps> = ({ context, onBackToCodex }) => {
  const [activeNav, setActiveNav] = useState<string>('Dashboard');
  const [searchQuery, setSearchQuery] = useState('');
  const [activeSource, setActiveSource] = useState<SourceChannel>('scan');
  const [demoModeNotice, setDemoModeNotice] = useState(true);
  const [highGlow, setHighGlow] = useState(true);
  const [selectedMetricPoint, setSelectedMetricPoint] = useState<number | null>(null);
  const [activeBarSeries, setActiveBarSeries] = useState<'all' | 'q4'>('all');

  const [scanPercent, setScanPercent] = useState(38);
  const [analysisProgress, setAnalysisProgress] = useState(30);
  const [writingProgress, setWritingProgress] = useState(25);
  const [decisionProgress, setDecisionProgress] = useState(20);
  const [typedLength, setTypedLength] = useState(0);
  const [isEditingDraft, setIsEditingDraft] = useState(false);
  const [draftText, setDraftText] = useState(context.draftParagraph);
  const [copiedDraft, setCopiedDraft] = useState(false);
  const [copiedAnswer, setCopiedAnswer] = useState(false);
  const [exported, setExported] = useState(false);
  const [isOutputReady, setIsOutputReady] = useState(false);
  const [checklist, setChecklist] = useState(context.checklist);
  const [finalChoice, setFinalChoice] = useState<'approved' | 'review'>('approved');

  const [openCardMenu, setOpenCardMenu] = useState<string | null>(null);
  const [showNotifications, setShowNotifications] = useState(false);
  const [showProfileMenu, setShowProfileMenu] = useState(false);
  const [showQuickPrompt, setShowQuickPrompt] = useState(false);
  const [quickPromptText, setQuickPromptText] = useState(context.prompt);
  const [activePromptDisplay, setActivePromptDisplay] = useState(context.prompt);
  const [replaySeed, setReplaySeed] = useState(0);
  const [stageScale, setStageScale] = useState(0.8);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  const canvasRef = useRef<HTMLDivElement>(null);

  const showToast = (msg: string) => {
    setToastMessage(msg);
    window.setTimeout(() => setToastMessage((cur) => (cur === msg ? null : cur)), 2200);
  };

  // Dynamically fit 1356x486 stage inside the available canvas container without overflow
  useEffect(() => {
    const el = canvasRef.current;
    if (!el) return;

    const updateScale = () => {
      const { width, height } = el.getBoundingClientRect();
      if (width <= 0 || height <= 0) return;
      const scaleX = (width - 24) / STAGE_WIDTH;
      const scaleY = (height - 16) / STAGE_HEIGHT;
      const next = Math.min(1, Math.max(0.4, Math.min(scaleX, scaleY)));
      setStageScale(next);
    };

    updateScale();
    const observer = new ResizeObserver(updateScale);
    observer.observe(el);
    window.addEventListener('resize', updateScale);
    return () => {
      observer.disconnect();
      window.removeEventListener('resize', updateScale);
    };
  }, []);

  // Sync when prompt context changes
  useEffect(() => {
    setDraftText(context.draftParagraph);
    setChecklist(context.checklist);
    setActivePromptDisplay(context.prompt);
    setQuickPromptText(context.prompt);
    setReplaySeed((s) => s + 1);
  }, [context]);

  // Animate the multi-agent pipeline and unlock OUTPUT panel
  useEffect(() => {
    setScanPercent(34);
    setAnalysisProgress(24);
    setWritingProgress(18);
    setDecisionProgress(15);
    setTypedLength(0);
    setIsOutputReady(false);

    const progressTimer = window.setInterval(() => {
      setScanPercent((p) => (p < 87 ? Math.min(87, p + 4) : 87));
      setAnalysisProgress((p) => (p < 76 ? Math.min(76, p + 3.5) : 76));
      setWritingProgress((p) => (p < 72 ? Math.min(72, p + 3.5) : 72));
      setDecisionProgress((p) => (p < 78 ? Math.min(78, p + 3.5) : 78));
    }, 45);

    const typingTimer = window.setInterval(() => {
      setTypedLength((len) => {
        if (len >= draftText.length) {
          window.clearInterval(typingTimer);
          return len;
        }
        return len + 4;
      });
    }, 22);

    const outputTimer = window.setTimeout(() => {
      setIsOutputReady(true);
    }, 1050);

    return () => {
      window.clearInterval(progressTimer);
      window.clearInterval(typingTimer);
      window.clearTimeout(outputTimer);
    };
  }, [replaySeed, draftText.length]);

  const handleSelectSource = (channel: SourceChannel) => {
    setActiveSource(channel);
    setReplaySeed((s) => s + 1);
    showToast(`Switched to ${SOURCE_META[channel].label}`);
  };

  const handleCopyDraft = () => {
    navigator.clipboard?.writeText(draftText);
    setCopiedDraft(true);
    showToast('Draft copied to clipboard');
    window.setTimeout(() => setCopiedDraft(false), 1500);
  };

  const handleCopyAnswer = () => {
    const formatted = `${context.finalAnswer}\n\nKey Findings:\n${context.keyFindings
      .map((f, i) => `${i + 1}. ${f}`)
      .join('\n')}`;
    navigator.clipboard?.writeText(formatted);
    setCopiedAnswer(true);
    showToast('Final answer copied');
    window.setTimeout(() => setCopiedAnswer(false), 1600);
  };

  const handleExportReport = () => {
    const content = [
      `# SYNAPSE OUTPUT`,
      ``,
      `> ${context.demoNotice}`,
      ``,
      `## Prompt`,
      context.prompt,
      ``,
      `## Answer`,
      context.finalAnswer,
      ``,
      `## Key Findings`,
      ...context.keyFindings.map((f, i) => `${i + 1}. ${f}`),
      ``,
      `## Sources`,
      ...context.sources.map((s) => `- ${s.label}`),
    ].join('\n');

    const blob = new Blob([content], { type: 'text/markdown;charset=utf-8' });
    const url = URL.createObjectURL(blob);
    const a = document.createElement('a');
    a.href = url;
    a.download = 'synapse-output.md';
    a.click();
    URL.revokeObjectURL(url);

    setExported(true);
    showToast('Exported synapse-output.md');
    window.setTimeout(() => setExported(false), 1600);
  };

  const toggleChecklistItem = (id: string) => {
    setChecklist((prev) =>
      prev.map((item) => (item.id === id ? { ...item, checked: !item.checked } : item)),
    );
  };

  const handleApplyQuickPrompt = (e: React.FormEvent) => {
    e.preventDefault();
    if (!quickPromptText.trim()) return;
    setActivePromptDisplay(context.prompt);
    setShowQuickPrompt(false);
    setReplaySeed((s) => s + 1);
    showToast('Re-running SYNAPSE demo flow');
  };

  const normalizedSearch = searchQuery.trim().toLowerCase();
  const isAgentHighlighted = (keywords: string) =>
    !normalizedSearch || keywords.toLowerCase().includes(normalizedSearch);

  const visibleDraft = isEditingDraft ? draftText : draftText.slice(0, typedLength);
  const isTyping = !isEditingDraft && typedLength < draftText.length;

  const currentSource = SOURCE_META[activeSource];
  const line1Text = currentSource.line1.replace('{count}', String(context.docCount));
  const topicsDisplay = currentSource.topicsSuffix
    ? `${context.topics}, ${currentSource.topicsSuffix}`
    : context.topics;

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#070B14] text-slate-100 select-none">
      {/* Left Sidebar */}
      <aside className="w-[172px] shrink-0 bg-[#0C101C] border-r border-[#1C2336] flex flex-col justify-between z-20">
        <div className="p-3.5 flex flex-col gap-5">
          {/* SYNAPSE Logo */}
          <div className="px-1.5 pt-1">
            <div className="flex items-center gap-2.5">
              <div className="w-7 h-7 rounded-full bg-gradient-to-tr from-[#3B82F6] via-[#8B5CF6] to-[#EC4899] p-[2px] shadow-[0_0_16px_rgba(139,92,246,0.45)] flex items-center justify-center shrink-0">
                <div className="w-full h-full rounded-full bg-[#0C101C] flex items-center justify-center">
                  <svg viewBox="0 0 24 24" className="w-4 h-4 text-[#A78BFA]" fill="none">
                    <path
                      d="M12 3a9 9 0 1 0 9 9"
                      stroke="currentColor"
                      strokeWidth="2.2"
                      strokeLinecap="round"
                    />
                    <path
                      d="M12 7a5 5 0 1 0 5 5"
                      stroke="#60A5FA"
                      strokeWidth="2.2"
                      strokeLinecap="round"
                    />
                    <circle cx="12" cy="12" r="1.8" fill="#E879F9" />
                  </svg>
                </div>
              </div>
              <span className="text-[13.5px] font-bold tracking-[0.04em] text-white">SYNAPSE</span>
            </div>
            <p className="mt-1.5 text-[9.5px] leading-[1.35] text-[#8C96AC]">
              A team of AI agents that has to show its work
            </p>
          </div>

          {/* Nav Menu */}
          <nav className="flex flex-col gap-1">
            {SIDEBAR_ITEMS.map(({ id, label, icon: Icon }) => {
              const isActive = activeNav === id;
              return (
                <button
                  key={id}
                  type="button"
                  onClick={() => {
                    if (id === 'Projects') {
                      onBackToCodex();
                      return;
                    }
                    setActiveNav(id);
                  }}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[12.5px] font-medium transition-all ${
                    isActive
                      ? 'bg-[#1A2236] text-white border border-[#2B3754] shadow-[inset_0_1px_0_rgba(255,255,255,0.06)]'
                      : 'text-[#8C96AC] border border-transparent hover:text-slate-200 hover:bg-white/[0.03]'
                  }`}
                >
                  <Icon className="w-4 h-4 shrink-0" />
                  <span>{label}</span>
                </button>
              );
            })}
          </nav>
        </div>

        {/* Bottom Actions */}
        <div className="p-3 border-t border-[#1C2336]/80 flex flex-col gap-1">
          <button
            type="button"
            onClick={onBackToCodex}
            className="w-full flex items-center gap-2.5 px-3 py-1.5 rounded-lg text-[12px] font-medium text-amber-300/90 hover:text-amber-200 hover:bg-amber-500/10 transition-colors"
          >
            <ArrowLeft className="w-3.5 h-3.5 shrink-0" />
            <span>New Prompt</span>
          </button>
          <button
            type="button"
            onClick={() => setActiveNav(activeNav === 'Settings' ? 'Dashboard' : 'Settings')}
            className={`w-full flex items-center gap-2.5 px-3 py-1.5 rounded-lg text-[12px] font-medium transition-colors ${
              activeNav === 'Settings'
                ? 'bg-[#1A2236] text-white'
                : 'text-[#8C96AC] hover:text-slate-200 hover:bg-white/[0.03]'
            }`}
          >
            <Settings className="w-3.5 h-3.5 shrink-0" />
            <span>Settings</span>
          </button>
        </div>
      </aside>

      {/* Main Workspace (min-w-0 min-h-0 prevents flexbox stretching past viewport) */}
      <div className="relative flex-1 min-w-0 min-h-0 flex flex-col overflow-hidden bg-[#070B14]">
        {/* Top Bar */}
        <header className="relative z-30 h-13 shrink-0 px-5 py-2 border-b border-[#192134] bg-[#0B0F1A]/90 backdrop-blur-md flex items-center justify-between gap-3">
          <div className="flex items-center gap-3 flex-1 min-w-0 max-w-[540px]">
            <div className="relative flex-1 min-w-[160px]">
              <Search className="w-3.5 h-3.5 text-[#6E7A93] absolute left-3 top-1/2 -translate-y-1/2 pointer-events-none" />
              <input
                type="text"
                value={searchQuery}
                onChange={(e) => setSearchQuery(e.target.value)}
                placeholder="Search..."
                className="w-full h-8 pl-8 pr-3 rounded-lg bg-[#121726] border border-[#222C42] text-[12px] text-slate-200 placeholder:text-[#6E7A93] focus:outline-none focus:border-blue-500/60 select-text"
              />
            </div>

            <button
              type="button"
              onClick={onBackToCodex}
              title={`Prompt: ${activePromptDisplay} (Click to return to SYNAPSE)`}
              className="hidden sm:inline-flex items-center gap-1.5 px-2.5 h-8 rounded-lg bg-[#121827] border border-[#26324B] hover:border-amber-400/50 text-[11px] text-slate-300 transition-colors max-w-[240px] truncate"
            >
              <span className="w-1.5 h-1.5 rounded-full bg-amber-400 shrink-0" />
              <span className="truncate">{activePromptDisplay}</span>
            </button>

            <span className="inline-flex items-center px-2.5 h-7 rounded-md bg-amber-500/10 border border-amber-400/40 text-[10px] font-semibold tracking-wider text-amber-300 uppercase shrink-0">
              DEMO DATA
            </span>
          </div>

          <div className="flex items-center gap-3.5 relative shrink-0">
            <button
              type="button"
              onClick={() => setShowQuickPrompt((v) => !v)}
              title="Edit & Re-run Prompt"
              className={`p-1.5 rounded-md transition-colors ${
                showQuickPrompt ? 'bg-blue-500/20 text-blue-300' : 'text-[#8C96AC] hover:text-white'
              }`}
            >
              <FileEdit className="w-4 h-4" />
            </button>

            <button
              type="button"
              onClick={() => {
                setShowNotifications((v) => !v);
                setShowProfileMenu(false);
              }}
              title="Agent Notifications"
              className="relative p-1.5 rounded-md text-[#8C96AC] hover:text-white transition-colors"
            >
              <Bell className="w-4 h-4" />
              <span className="absolute top-1 right-1 w-2 h-2 rounded-full bg-rose-500 ring-2 ring-[#0B0F1A]" />
            </button>

            {showNotifications && (
              <div className="absolute right-12 top-10 w-64 rounded-xl border border-[#27324D] bg-[#0F1526]/95 backdrop-blur-md p-3 shadow-2xl z-50 text-[11.5px]">
                <div className="flex items-center justify-between mb-2">
                  <span className="font-semibold text-white">Demo Events</span>
                  <button
                    type="button"
                    onClick={() => setShowNotifications(false)}
                    className="text-slate-400 hover:text-white"
                  >
                    <X className="w-3.5 h-3.5" />
                  </button>
                </div>
                <div className="space-y-2 text-slate-300">
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-emerald-400" />
                    <span>Source Finder checked {context.docCount} sources</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-amber-400" />
                    <span>Number Checker recalculated 125 x 24 = 3000</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-blue-400" />
                    <span>Report Writer composed Draft v2.1</span>
                  </div>
                  <div className="flex items-center gap-2">
                    <span className="w-1.5 h-1.5 rounded-full bg-teal-300" />
                    <span>Reviewer A flagged 2 unverified claims</span>
                  </div>
                </div>
              </div>
            )}

            <button
              type="button"
              onClick={() => {
                setShowProfileMenu((v) => !v);
                setShowNotifications(false);
              }}
              className="flex items-center gap-2 pl-1 pr-1.5 py-1 rounded-full hover:bg-white/[0.04] transition-colors"
            >
              <div className="w-7 h-7 rounded-full border border-[#3B4C73] bg-gradient-to-br from-[#1E2B48] to-[#121A2E] flex items-center justify-center text-[10px] font-semibold text-slate-200">
                DU
              </div>
              <span className="text-[12.5px] font-medium text-slate-200">Demo User</span>
              <ChevronDown className="w-3.5 h-3.5 text-[#8C96AC]" />
            </button>

            {showProfileMenu && (
              <div className="absolute right-0 top-10 w-44 rounded-xl border border-[#27324D] bg-[#0F1526]/95 backdrop-blur-md p-1.5 shadow-2xl z-50 text-[11.5px]">
                <button
                  type="button"
                  onClick={() => {
                    setReplaySeed((s) => s + 1);
                    setShowProfileMenu(false);
                  }}
                  className="w-full text-left px-2.5 py-1.5 rounded-lg hover:bg-white/[0.06] text-slate-200"
                >
                  Replay Agent Flow
                </button>
                <button
                  type="button"
                  onClick={() => {
                    setShowProfileMenu(false);
                    onBackToCodex();
                  }}
                  className="w-full text-left px-2.5 py-1.5 rounded-lg hover:bg-white/[0.06] text-amber-300"
                >
                  Back to SYNAPSE Prompt
                </button>
              </div>
            )}
          </div>
        </header>

        {/* Inline Quick Prompt Bar */}
        {showQuickPrompt && (
          <form
            onSubmit={handleApplyQuickPrompt}
            className="relative z-30 px-5 py-2 bg-[#0F1627] border-b border-blue-500/30 flex items-center gap-2"
          >
            <input
              type="text"
              value={quickPromptText}
              onChange={(e) => setQuickPromptText(e.target.value)}
              placeholder="Update prompt and re-run flow..."
              className="flex-1 h-8 px-3 rounded-lg bg-[#090E1A] border border-[#2A3958] text-[12px] text-white focus:outline-none focus:border-blue-400 select-text"
            />
            <button
              type="submit"
              className="px-3 h-8 rounded-lg bg-blue-600 hover:bg-blue-500 text-[11.5px] font-medium text-white"
            >
              Run Flow
            </button>
            <button
              type="button"
              onClick={() => setShowQuickPrompt(false)}
              className="px-2 h-8 text-[11.5px] text-slate-400 hover:text-white"
            >
              Cancel
            </button>
          </form>
        )}

        {/* SYNAPSE Flow Canvas */}
        <main
          ref={canvasRef}
          className="relative flex-1 min-w-0 min-h-0 overflow-hidden flex items-center justify-center"
        >
          {/* Technical Background Layers */}
          <div className="absolute inset-0 orchestra-grid pointer-events-none" />
          <div
            className="absolute inset-0 pointer-events-none"
            style={{
              background:
                'radial-gradient(ellipse at 50% 48%, rgba(30, 58, 138, 0.14) 0%, rgba(7, 11, 20, 0.85) 75%)',
            }}
          />

          {/* Decorative PCB Circuit Traces */}
          <svg
            className="absolute inset-0 w-full h-full pointer-events-none opacity-25"
            viewBox="0 0 1200 680"
            preserveAspectRatio="none"
          >
            <g stroke="#3B82F6" strokeWidth="1" fill="none" opacity="0.45">
              <path d="M980 40 L1060 40 L1095 75 L1180 75" />
              <path d="M1010 70 L1070 70 L1100 100 L1190 100" />
              <path d="M1090 10 L1090 48 L1130 88 L1130 160" />
              <circle cx="980" cy="40" r="2.5" fill="#60A5FA" />
              <circle cx="1010" cy="70" r="2.5" fill="#60A5FA" />
              <circle cx="1130" cy="160" r="2.5" fill="#60A5FA" />

              <path d="M20 560 L110 560 L145 595 L230 595" />
              <path d="M50 590 L100 590 L135 625 L260 625" />
              <path d="M140 650 L140 605 L180 565 L180 510" />
              <circle cx="230" cy="595" r="2.5" fill="#60A5FA" />
              <circle cx="180" cy="510" r="2.5" fill="#60A5FA" />
            </g>
          </svg>

          {/* Toast Feedback */}
          {toastMessage && (
            <div className="absolute top-3 left-1/2 -translate-x-1/2 z-50 px-3.5 py-1.5 rounded-full border border-teal-400/40 bg-[#0D1628]/95 text-[11px] font-medium text-teal-200 shadow-lg">
              {toastMessage}
            </div>
          )}

          {/* Optional Logs Drawer */}
          {activeNav === 'Logs' && (
            <div className="absolute top-4 right-5 z-40 w-80 rounded-xl border border-[#26324E] bg-[#0D1322]/95 backdrop-blur-md p-3.5 shadow-2xl">
              <div className="flex items-center justify-between mb-2">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-blue-300">
                  Demo execution log
                </span>
                <button
                  type="button"
                  onClick={() => setActiveNav('Dashboard')}
                  className="text-[11px] text-slate-400 hover:text-white"
                >
                  Close
                </button>
              </div>
              <div className="space-y-1.5 font-mono text-[10.5px] text-slate-300">
                <div>[04:28:11] Task → {context.mode.toUpperCase()}</div>
                <div className="text-emerald-400">
                  [04:28:12] Source Finder ({currentSource.label}): {context.docCount} sources
                </div>
                <div className="text-amber-300">[04:28:13] Number Checker: 125 x 24 → 3000</div>
                <div className="text-blue-300">[04:28:14] Report Writer: Draft v2.1 streamed</div>
                <div className="text-orange-300">
                  [04:28:15] Reviewer A: {finalChoice === 'approved' ? 'Approved' : 'Review Required'}
                </div>
                <div className="text-teal-300">[04:28:16] Output: Sample answer ready</div>
              </div>
            </div>
          )}

          {/* Optional Settings Drawer */}
          {activeNav === 'Settings' && (
            <div className="absolute top-4 right-5 z-40 w-72 rounded-xl border border-[#26324E] bg-[#0D1322]/95 backdrop-blur-md p-3.5 shadow-2xl space-y-3">
              <div className="flex items-center justify-between">
                <span className="text-[11px] font-semibold uppercase tracking-wider text-purple-300">
                  Demo Controls
                </span>
                <button
                  type="button"
                  onClick={() => setActiveNav('Dashboard')}
                  className="text-[11px] text-slate-400 hover:text-white"
                >
                  Close
                </button>
              </div>
              <label className="flex items-center justify-between text-[11.5px] text-slate-200 cursor-pointer">
                <span>Show Demo Mode Banner</span>
                <input
                  type="checkbox"
                  checked={demoModeNotice}
                  onChange={(e) => {
                    setDemoModeNotice(e.target.checked);
                    showToast(e.target.checked ? 'Demo banner shown' : 'Demo banner hidden');
                  }}
                  className="accent-emerald-400"
                />
              </label>
              <label className="flex items-center justify-between text-[11.5px] text-slate-200 cursor-pointer">
                <span>Neon Connector Glow</span>
                <input
                  type="checkbox"
                  checked={highGlow}
                  onChange={(e) => setHighGlow(e.target.checked)}
                  className="accent-purple-400"
                />
              </label>
              <button
                type="button"
                onClick={() => {
                  setReplaySeed((s) => s + 1);
                  setActiveNav('Dashboard');
                }}
                className="w-full h-8 rounded-lg bg-blue-600/80 hover:bg-blue-500 text-[11.5px] font-medium text-white"
              >
                Re-run All 4 Agents
              </button>
            </div>
          )}

          {/* Wrapper box matches scaled layout dimensions so flexbox NEVER clips right/left */}
          <div
            style={{
              width: STAGE_WIDTH * stageScale,
              height: STAGE_HEIGHT * stageScale,
            }}
            className="relative z-10 shrink-0"
          >
            <div
              style={{
                width: STAGE_WIDTH,
                height: STAGE_HEIGHT,
                transform: `scale(${stageScale})`,
                transformOrigin: 'top left',
              }}
              className="relative"
            >
              {/* Glowing Connector SVG Layer */}
              <svg
                viewBox={`0 0 ${STAGE_WIDTH} ${STAGE_HEIGHT}`}
                className="absolute inset-0 w-full h-full pointer-events-none overflow-visible"
                fill="none"
              >
                <defs>
                  <filter id="neonGlow" x="-30%" y="-30%" width="160%" height="160%">
                    <feGaussianBlur stdDeviation={highGlow ? 5 : 2} result="blur1" />
                    <feGaussianBlur stdDeviation={highGlow ? 11 : 4} result="blur2" />
                    <feMerge>
                      <feMergeNode in="blur2" />
                      <feMergeNode in="blur1" />
                      <feMergeNode in="SourceGraphic" />
                    </feMerge>
                  </filter>

                  <linearGradient id="gradTop12" x1="127" y1="68" x2="395" y2="68" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#22D3EE" />
                    <stop offset="50%" stopColor="#60A5FA" />
                    <stop offset="100%" stopColor="#D946EF" />
                  </linearGradient>

                  <linearGradient id="gradMid12" x1="238" y1="335" x2="284" y2="235" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#34D399" />
                    <stop offset="55%" stopColor="#A855F7" />
                    <stop offset="100%" stopColor="#60A5FA" />
                  </linearGradient>

                  <linearGradient id="gradBot23" x1="395" y1="408" x2="552" y2="235" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#38BDF8" />
                    <stop offset="55%" stopColor="#A855F7" />
                    <stop offset="100%" stopColor="#60A5FA" />
                  </linearGradient>

                  <linearGradient id="gradTop34" x1="663" y1="68" x2="931" y2="68" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#3B82F6" />
                    <stop offset="50%" stopColor="#38BDF8" />
                    <stop offset="100%" stopColor="#E879F9" />
                  </linearGradient>

                  <linearGradient id="gradBot34" x1="774" y1="235" x2="931" y2="408" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#818CF8" />
                    <stop offset="50%" stopColor="#A855F7" />
                    <stop offset="100%" stopColor="#E879F9" />
                  </linearGradient>

                  <linearGradient id="gradOut45" x1="1042" y1="238" x2="1086" y2="238" gradientUnits="userSpaceOnUse">
                    <stop offset="0%" stopColor="#FB923C" />
                    <stop offset="50%" stopColor="#C084FC" />
                    <stop offset="100%" stopColor="#5EEAD4" />
                  </linearGradient>

                  <marker id="arrowPurple" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto-start-reverse">
                    <path d="M 1 1 L 9 5 L 1 9 z" fill="#E879F9" />
                  </marker>
                  <marker id="arrowBlue" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto-start-reverse">
                    <path d="M 1 1 L 9 5 L 1 9 z" fill="#93C5FD" />
                  </marker>
                  <marker id="arrowOutput" viewBox="0 0 10 10" refX="7" refY="5" markerWidth="4.5" markerHeight="4.5" orient="auto-start-reverse">
                    <path d="M 1 1 L 9 5 L 1 9 z" fill="#A855F7" />
                  </marker>
                </defs>

                {/* 1. Top Arch: Research -> Analysis */}
                <path
                  d="M 127 68 L 127 36 Q 127 22 141 22 L 381 22 Q 395 22 395 36 L 395 62"
                  stroke="url(#gradTop12)"
                  strokeWidth="4"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowPurple)"
                />
                <path
                  d="M 127 68 L 127 36 Q 127 22 141 22 L 381 22 Q 395 22 395 36 L 395 62"
                  stroke="#F0F9FF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  opacity="0.85"
                />
                <path
                  d="M 127 68 L 127 36 Q 127 22 141 22 L 381 22 Q 395 22 395 36 L 395 62"
                  stroke="#FFFFFF"
                  strokeWidth="3"
                  strokeLinecap="round"
                  className="animate-flow-particles"
                />

                {/* 2. Mid Connector: Research -> Analysis */}
                <path
                  d="M 238 338 L 250 338 Q 261 338 261 325 L 261 248 Q 261 235 272 235 L 279 235"
                  stroke="url(#gradMid12)"
                  strokeWidth="3.8"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowBlue)"
                />
                <path
                  d="M 238 338 L 250 338 Q 261 338 261 325 L 261 248 Q 261 235 272 235 L 279 235"
                  stroke="#F5F3FF"
                  strokeWidth="1.5"
                  strokeLinecap="round"
                  opacity="0.85"
                />
                <path
                  d="M 238 338 L 250 338 Q 261 338 261 325 L 261 248 Q 261 235 272 235 L 279 235"
                  stroke="#FFFFFF"
                  strokeWidth="2.8"
                  strokeLinecap="round"
                  className="animate-flow-particles"
                />

                {/* 3. Bottom-Up S-Curve: Analysis -> Writing */}
                <path
                  d="M 395 408 L 395 436 Q 395 450 409 450 L 515 450 Q 529 450 529 436 L 529 249 Q 529 235 541 235 L 547 235"
                  stroke="url(#gradBot23)"
                  strokeWidth="4"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowBlue)"
                />
                <path
                  d="M 395 408 L 395 436 Q 395 450 409 450 L 515 450 Q 529 450 529 436 L 529 249 Q 529 235 541 235 L 547 235"
                  stroke="#EFF6FF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  opacity="0.85"
                />
                <path
                  d="M 395 408 L 395 436 Q 395 450 409 450 L 515 450 Q 529 450 529 436 L 529 249 Q 529 235 541 235 L 547 235"
                  stroke="#FFFFFF"
                  strokeWidth="3"
                  strokeLinecap="round"
                  className="animate-flow-particles"
                />

                {/* 4. Top Arch: Writing -> Decision */}
                <path
                  d="M 663 68 L 663 36 Q 663 22 677 22 L 917 22 Q 931 22 931 36 L 931 62"
                  stroke="url(#gradTop34)"
                  strokeWidth="4"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowPurple)"
                />
                <path
                  d="M 663 68 L 663 36 Q 663 22 677 22 L 917 22 Q 931 22 931 36 L 931 62"
                  stroke="#F5F3FF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  opacity="0.85"
                />
                <path
                  d="M 663 68 L 663 36 Q 663 22 677 22 L 917 22 Q 931 22 931 36 L 931 62"
                  stroke="#FFFFFF"
                  strokeWidth="3"
                  strokeLinecap="round"
                  className="animate-flow-particles"
                />

                {/* 5. Bottom Loop: Writing -> Decision */}
                <path
                  d="M 774 235 L 785 235 Q 797 235 797 249 L 797 436 Q 797 450 811 450 L 917 450 Q 931 450 931 436 L 931 414"
                  stroke="url(#gradBot34)"
                  strokeWidth="4"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowPurple)"
                />
                <path
                  d="M 774 235 L 785 235 Q 797 235 797 249 L 797 436 Q 797 450 811 450 L 917 450 Q 931 450 931 436 L 931 414"
                  stroke="#FDF4FF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  opacity="0.85"
                />
                <path
                  d="M 774 235 L 785 235 Q 797 235 797 249 L 797 436 Q 797 450 811 450 L 917 450 Q 931 450 931 436 L 931 414"
                  stroke="#FFFFFF"
                  strokeWidth="3"
                  strokeLinecap="round"
                  className="animate-flow-particles-reverse"
                />

                {/* 6. Output Connector: Decision -> OUTPUT Panel */}
                <path
                  d="M 1042 238 L 1082 238"
                  stroke="url(#gradOut45)"
                  strokeWidth="4"
                  strokeLinecap="round"
                  filter="url(#neonGlow)"
                  className="animate-flow-pulse"
                  markerEnd="url(#arrowOutput)"
                />
                <path
                  d="M 1042 238 L 1082 238"
                  stroke="#F5F3FF"
                  strokeWidth="1.6"
                  strokeLinecap="round"
                  opacity="0.95"
                />
                <path
                  d="M 1042 238 L 1082 238"
                  stroke="#FFFFFF"
                  strokeWidth="2.8"
                  strokeLinecap="round"
                  className="animate-flow-particles"
                />

                {/* Ambient Floating Glow Sparks */}
                <g className="animate-spark">
                  <circle cx="195" cy="14" r="2" fill="#38BDF8" />
                  <circle cx="320" cy="36" r="1.8" fill="#C084FC" />
                  <circle cx="445" cy="460" r="2" fill="#60A5FA" />
                  <circle cx="740" cy="14" r="2" fill="#A78BFA" />
                  <circle cx="855" cy="460" r="2" fill="#E879F9" />
                </g>
              </svg>

              {/* Agent Row Tag */}
              <div
                style={{ left: 16, top: 38 }}
                className="absolute z-20 inline-flex items-center gap-1.5 px-2.5 py-0.5 rounded-full border border-indigo-400/35 bg-[#10172B]/90 text-[9.5px] font-medium text-indigo-200 tracking-wide shadow-sm"
              >
                <span className="w-1.5 h-1.5 rounded-full bg-indigo-400" />
                <span>Created from the task</span>
              </div>

              {/* ================= CARD 1: SOURCE FINDER ================= */}
              <section
                style={{ left: 16, top: 68, width: 222, height: 340 }}
                className={`absolute rounded-2xl border border-[#22D39A]/70 bg-[#0D1322]/92 backdrop-blur-md p-3.5 flex flex-col justify-between shadow-[0_0_28px_rgba(34,211,154,0.16),inset_0_1px_0_rgba(34,211,154,0.2)] transition-opacity ${
                  isAgentHighlighted('source finder scanning documents topics sample data')
                    ? 'opacity-100'
                    : 'opacity-35'
                }`}
              >
                <div className="relative">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-[#12382E] border border-[#22D39A]/50 flex items-center justify-center text-[#34D399] shadow-[0_0_12px_rgba(34,211,154,0.3)]">
                        <Settings className="w-4 h-4 animate-[spin_9s_linear_infinite]" />
                      </div>
                      <div>
                        <div className="text-[11px] font-bold tracking-wide text-white leading-tight">
                          SOURCE FINDER
                        </div>
                        <div className="text-[10px] font-medium text-[#34D399] mt-0.5">
                          Active · {currentSource.label}
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setOpenCardMenu(openCardMenu === 'research' ? null : 'research')}
                      className="text-[#7E8AA3] hover:text-white p-0.5 rounded"
                    >
                      <MoreHorizontal className="w-4 h-4" />
                    </button>
                  </div>

                  {openCardMenu === 'research' && (
                    <div className="absolute right-0 top-7 w-40 rounded-lg border border-[#2B3B5E] bg-[#0E1629] p-1 shadow-xl z-30 text-[10.5px]">
                      <button
                        type="button"
                        onClick={() => {
                          setReplaySeed((s) => s + 1);
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-slate-200"
                      >
                        Re-run Demo Scan
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          handleSelectSource('dataset');
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-emerald-300"
                      >
                        Load Sample Table
                      </button>
                    </div>
                  )}

                  <div className="mt-3">
                    <div className="flex items-center justify-between text-[9px] font-semibold tracking-wider text-[#94A3B8] uppercase">
                      <span>SCANNING SOURCES</span>
                      <span className="text-slate-200">{scanPercent}%</span>
                    </div>
                    <div className="mt-1.5 h-1.5 w-full rounded-full bg-[#192236] overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#10B981] to-[#34D399] shadow-[0_0_8px_#34D399] transition-all duration-150"
                        style={{ width: `${scanPercent}%` }}
                      />
                    </div>
                  </div>

                  {/* 5 Interactive Sample Source Buttons */}
                  <div className="mt-3 grid grid-cols-5 gap-1.5">
                    {(
                      [
                        { id: 'scan', icon: ScanLine, title: 'Demo data' },
                        { id: 'dataset', icon: Database, title: 'Sample table' },
                        { id: 'link', icon: Link2, title: 'Sample links' },
                        { id: 'globe', icon: Globe, title: 'Demo feed' },
                        { id: 'docs', icon: FileText, title: 'Doc archive' },
                      ] as const
                    ).map(({ id, icon: Icon, title }) => {
                      const isSelected = activeSource === id;
                      return (
                        <button
                          key={id}
                          type="button"
                          title={title}
                          onClick={() => handleSelectSource(id)}
                          className={`h-8 rounded-lg border flex items-center justify-center transition-all ${
                            isSelected
                              ? 'bg-[#10382E] border-[#34D399]/80 text-[#34D399] shadow-[0_0_10px_rgba(52,211,153,0.3)]'
                              : 'bg-[#141C2E] border-[#25314B] text-[#8C98B0] hover:text-slate-200 hover:border-[#34D399]/40'
                          }`}
                        >
                          <Icon className="w-3.5 h-3.5" />
                        </button>
                      );
                    })}
                  </div>

                  <div className="mt-2.5 text-[10px] leading-[1.45] text-[#CBD5E1]">
                    <div className="font-medium text-slate-200">{line1Text}</div>
                    <div className="text-[#94A3B8]">{currentSource.line2}</div>
                    <div className="mt-1.5 text-[#94A3B8]">
                      Key Topics:{' '}
                      <span className="text-slate-200 font-medium">{topicsDisplay}</span>
                    </div>
                  </div>
                </div>

                {/* Bottom Branching Mini Diagram */}
                <div className="mt-2 pt-1.5 relative h-[76px] flex items-center justify-between px-1">
                  <svg
                    viewBox="0 0 185 72"
                    className="absolute inset-0 w-full h-full pointer-events-none"
                    fill="none"
                  >
                    <path d="M 30 36 C 48 36 48 16 68 16" stroke="#34D399" strokeWidth="1.6" />
                    <path d="M 30 36 C 48 36 48 56 68 56" stroke="#818CF8" strokeWidth="1.6" />
                    <path d="M 102 16 L 136 16" stroke="#818CF8" strokeWidth="1.6" />
                    <path d="M 102 56 L 136 56" stroke="#818CF8" strokeWidth="1.6" />
                  </svg>

                  <button
                    type="button"
                    onClick={() => handleSelectSource(activeSource)}
                    title="Re-trigger sample source stream"
                    className="relative z-10 w-8 h-10 rounded-lg bg-[#133B30] border border-[#34D399]/80 flex items-center justify-center text-[#34D399] shadow-[0_0_12px_rgba(52,211,153,0.3)] hover:scale-105 transition-transform"
                  >
                    {activeSource === 'dataset' ? (
                      <Database className="w-4 h-4" />
                    ) : (
                      <FileText className="w-4 h-4" />
                    )}
                  </button>

                  <div className="relative z-10 flex flex-col gap-2">
                    <button
                      type="button"
                      onClick={() => handleSelectSource('link')}
                      title="Inspect Link Node"
                      className="w-7 h-7 rounded-md bg-[#161F33] border border-[#32405E] hover:border-[#34D399]/60 flex items-center justify-center text-[#94A3B8] hover:text-white"
                    >
                      <FileText className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleSelectSource('globe')}
                      title="Inspect Demo Feed Node"
                      className="w-7 h-7 rounded-md bg-[#161F33] border border-[#32405E] hover:border-[#34D399]/60 flex items-center justify-center text-[#94A3B8] hover:text-white"
                    >
                      <FileText className="w-3.5 h-3.5" />
                    </button>
                  </div>

                  <div className="relative z-10 flex flex-col gap-2">
                    <button
                      type="button"
                      onClick={() => handleSelectSource('docs')}
                      title="Inspect Doc Cluster A"
                      className="w-7 h-7 rounded-md bg-[#161F33] border border-[#32405E] hover:border-[#34D399]/60 flex items-center justify-center text-[#94A3B8] hover:text-white"
                    >
                      <FileText className="w-3.5 h-3.5" />
                    </button>
                    <button
                      type="button"
                      onClick={() => handleSelectSource('dataset')}
                      title="Inspect Sample Cluster B"
                      className="w-7 h-7 rounded-md bg-[#161F33] border border-[#32405E] hover:border-[#34D399]/60 flex items-center justify-center text-[#94A3B8] hover:text-white"
                    >
                      <FileText className="w-3.5 h-3.5" />
                    </button>
                  </div>
                </div>
              </section>

              {/* ================= CARD 2: NUMBER CHECKER ================= */}
              <section
                style={{ left: 284, top: 68, width: 222, height: 340 }}
                className={`absolute rounded-2xl border border-[#EAB308]/70 bg-[#0D1322]/92 backdrop-blur-md p-3.5 flex flex-col justify-between shadow-[0_0_28px_rgba(234,179,8,0.16),inset_0_1px_0_rgba(234,179,8,0.2)] transition-opacity ${
                  isAgentHighlighted('number checker synthesizing data trends metrics')
                    ? 'opacity-100'
                    : 'opacity-35'
                }`}
              >
                <div className="relative">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-[#352C12] border border-[#FACC15]/50 flex items-center justify-center text-[#FACC15] shadow-[0_0_12px_rgba(250,204,21,0.28)]">
                        <PieChart className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="text-[11px] font-bold tracking-wide text-white leading-tight">
                          NUMBER CHECKER
                        </div>
                        <div className="text-[10px] font-medium text-[#FACC15] mt-0.5">
                          Processing
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setOpenCardMenu(openCardMenu === 'analysis' ? null : 'analysis')}
                      className="text-[#7E8AA3] hover:text-white p-0.5 rounded"
                    >
                      <MoreHorizontal className="w-4 h-4" />
                    </button>
                  </div>

                  {openCardMenu === 'analysis' && (
                    <div className="absolute right-0 top-7 w-40 rounded-lg border border-[#2B3B5E] bg-[#0E1629] p-1 shadow-xl z-30 text-[10.5px]">
                      <button
                        type="button"
                        onClick={() => {
                          setActiveBarSeries((s) => (s === 'all' ? 'q4' : 'all'));
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-slate-200"
                      >
                        Toggle Q4 Series
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setReplaySeed((s) => s + 1);
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-amber-300"
                      >
                        Resynthesize Charts
                      </button>
                    </div>
                  )}

                  <div className="mt-3">
                    <div className="flex items-center justify-between text-[9px] font-semibold tracking-wider text-[#94A3B8] uppercase">
                      <span>SYNTHESIZING DATA</span>
                      <span className="text-slate-300">{Math.round(analysisProgress)}%</span>
                    </div>
                    <div className="mt-1.5 h-1.5 w-full rounded-full bg-[#192236] overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#CA8A04] to-[#FACC15] shadow-[0_0_8px_#FACC15] transition-all duration-150"
                        style={{ width: `${analysisProgress}%` }}
                      />
                    </div>
                  </div>
                </div>

                {/* Bar Chart */}
                <div className="mt-2.5 rounded-xl border border-[#232D45] bg-[#101728]/90 p-2.5">
                  <div className="flex items-center justify-between text-[9.5px] mb-1.5">
                    <span className="font-semibold text-slate-200">Data Trends Q4</span>
                    <button
                      type="button"
                      onClick={() => setActiveBarSeries((s) => (s === 'all' ? 'q4' : 'all'))}
                      className="flex items-center gap-2 text-[8.5px] text-[#94A3B8] hover:text-white"
                    >
                      <span className="flex items-center gap-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#FACC15]" />
                        Q4
                      </span>
                      <span className="flex items-center gap-1 opacity-80">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#64748B]" />
                        Dot
                      </span>
                    </button>
                  </div>

                  <div className="flex items-end gap-1.5 h-[60px]">
                    <div className="flex flex-col justify-between h-full text-[7.5px] text-[#64748B] pr-0.5 leading-none">
                      <span>30</span>
                      <span>20</span>
                      <span>10</span>
                      <span>0</span>
                    </div>

                    <div className="flex-1 flex items-end justify-between h-full gap-1.5 border-b border-[#253049] pb-0.5">
                      {BAR_DATA.map((bar, idx) => (
                        <div key={idx} className="flex-1 flex flex-col justify-end h-full">
                          {activeBarSeries === 'all' && (
                            <div
                              className="w-full rounded-t-[2px] bg-[#64748B]/70 transition-all"
                              style={{ height: `${bar.gray}%` }}
                            />
                          )}
                          <div
                            className="w-full bg-[#FACC15] transition-all"
                            style={{ height: `${bar.yellow}%` }}
                          />
                        </div>
                      ))}
                    </div>
                  </div>
                  <div className="flex justify-between pl-4 pt-1 text-[7.5px] text-[#64748B]">
                    {BAR_DATA.map((b, i) => (
                      <span key={i}>{b.label}</span>
                    ))}
                  </div>
                </div>

                {/* Line Chart */}
                <div className="mt-2 rounded-xl border border-[#232D45] bg-[#101728]/90 p-2.5">
                  <div className="flex items-center justify-between text-[9.5px] mb-1">
                    <span className="font-semibold text-slate-200">
                      Insight Metrics{' '}
                      {selectedMetricPoint !== null && (
                        <span className="text-[#FACC15] font-mono">
                          ({LINE_POINTS[selectedMetricPoint].value})
                        </span>
                      )}
                    </span>
                    <div className="flex items-center gap-2 text-[8.5px] text-[#94A3B8]">
                      <span className="flex items-center gap-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#FACC15]" />
                        89%
                      </span>
                      <span className="flex items-center gap-1">
                        <span className="w-1.5 h-1.5 rounded-full bg-[#94A3B8]" />
                        165%
                      </span>
                    </div>
                  </div>

                  <div className="flex items-center gap-1 h-[54px]">
                    <div className="flex flex-col justify-between h-full text-[7.5px] text-[#64748B] leading-none">
                      <span>60</span>
                      <span>40</span>
                      <span>20</span>
                      <span>0</span>
                    </div>
                    <svg viewBox="0 0 180 50" className="flex-1 h-full overflow-visible">
                      <line x1="0" y1="46" x2="176" y2="46" stroke="#253049" strokeWidth="1" />
                      <polyline
                        fill="none"
                        stroke="#FACC15"
                        strokeWidth="1.8"
                        points={LINE_POINTS.map((p) => `${p.x},${p.y}`).join(' ')}
                      />
                      {LINE_POINTS.map((pt, idx) => (
                        <circle
                          key={idx}
                          cx={pt.x}
                          cy={pt.y}
                          r={selectedMetricPoint === idx || idx === LINE_POINTS.length - 1 ? 3.2 : 2.2}
                          fill="#FDE047"
                          className="cursor-pointer"
                          onClick={() => setSelectedMetricPoint(idx)}
                        />
                      ))}
                    </svg>
                  </div>
                  <div className="flex justify-between pl-4 pt-1 text-[7.5px] text-[#64748B]">
                    {LINE_POINTS.map((pt, idx) => (
                      <span key={idx}>{pt.label}</span>
                    ))}
                  </div>
                </div>
              </section>

              {/* ================= CARD 3: REPORT WRITER ================= */}
              <section
                style={{ left: 552, top: 68, width: 222, height: 340 }}
                className={`absolute rounded-2xl border border-[#3B82F6]/75 bg-[#0D1322]/92 backdrop-blur-md p-3.5 flex flex-col justify-between shadow-[0_0_28px_rgba(59,130,246,0.18),inset_0_1px_0_rgba(59,130,246,0.25)] transition-opacity ${
                  isAgentHighlighted('report writer drafting text editor')
                    ? 'opacity-100'
                    : 'opacity-35'
                }`}
              >
                <div className="relative">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-[#16294D] border border-[#60A5FA]/50 flex items-center justify-center text-[#60A5FA] shadow-[0_0_12px_rgba(96,165,250,0.3)]">
                        <PenLine className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="text-[11px] font-bold tracking-wide text-white leading-tight">
                          REPORT WRITER
                        </div>
                        <div className="text-[10px] font-medium text-[#60A5FA] mt-0.5">
                          Composing
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setOpenCardMenu(openCardMenu === 'writing' ? null : 'writing')}
                      className="text-[#7E8AA3] hover:text-white p-0.5 rounded"
                    >
                      <MoreHorizontal className="w-4 h-4" />
                    </button>
                  </div>

                  {openCardMenu === 'writing' && (
                    <div className="absolute right-0 top-7 w-36 rounded-lg border border-[#2B3B5E] bg-[#0E1629] p-1 shadow-xl z-30 text-[10.5px]">
                      <button
                        type="button"
                        onClick={() => {
                          setIsEditingDraft((v) => !v);
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-slate-200"
                      >
                        {isEditingDraft ? 'Finish Editing' : 'Edit Draft'}
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          handleCopyDraft();
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-blue-300"
                      >
                        Copy Draft
                      </button>
                    </div>
                  )}

                  <div className="mt-3">
                    <div className="flex items-center justify-between text-[9px] font-semibold tracking-wider text-[#94A3B8] uppercase">
                      <span>DRAFTING REPORT</span>
                      <span className="text-slate-300">{Math.round(writingProgress)}%</span>
                    </div>
                    <div className="mt-1.5 h-1.5 w-full rounded-full bg-[#192236] overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#2563EB] to-[#60A5FA] shadow-[0_0_8px_#60A5FA] transition-all duration-150"
                        style={{ width: `${writingProgress}%` }}
                      />
                    </div>
                  </div>
                </div>

                <div className="mt-2.5 flex-1 rounded-xl border border-[#232D45] bg-[#101728]/90 p-2.5 flex flex-col justify-between overflow-hidden">
                  <div className="flex items-center justify-between pb-1.5 border-b border-[#1E2942] text-[9.5px]">
                    <span className="font-semibold text-slate-300">Text Editor</span>
                    <div className="flex items-center gap-1.5 text-[#8C98B0]">
                      <span>v2.1</span>
                      <button
                        type="button"
                        onClick={handleCopyDraft}
                        title="Copy draft"
                        className="hover:text-white transition-colors"
                      >
                        <Copy className="w-3 h-3" />
                      </button>
                    </div>
                  </div>

                  <div className="my-2 flex-1 overflow-y-auto pr-0.5">
                    {isEditingDraft ? (
                      <textarea
                        value={draftText}
                        onChange={(e) => setDraftText(e.target.value)}
                        className="w-full h-full resize-none bg-transparent text-[10px] leading-[1.45] text-slate-200 focus:outline-none select-text"
                      />
                    ) : (
                      <p className="text-[10px] leading-[1.45] text-slate-300 select-text">
                        {visibleDraft}
                        <span
                          className={`inline-block w-[1.5px] h-[11px] bg-[#60A5FA] align-middle ml-0.5 ${
                            isTyping ? 'opacity-100' : 'animate-cursor'
                          }`}
                        />
                      </p>
                    )}
                  </div>

                  <div className="pt-1.5 border-t border-[#1E2942] flex items-center justify-between text-[9.5px] text-[#8C98B0]">
                    <span>{copiedDraft ? 'Copied!' : 'Draft: v2.1'}</span>
                    <div className="flex items-center gap-1.5">
                      <button
                        type="button"
                        onClick={() => setReplaySeed((s) => s + 1)}
                        title="Regenerate draft"
                        className="w-5 h-5 rounded bg-[#172138] border border-[#273554] hover:border-blue-400/60 flex items-center justify-center text-slate-300"
                      >
                        <RefreshCw className="w-2.5 h-2.5" />
                      </button>
                      <button
                        type="button"
                        onClick={() => setIsEditingDraft((v) => !v)}
                        title="Toggle edit mode"
                        className={`w-5 h-5 rounded border flex items-center justify-center ${
                          isEditingDraft
                            ? 'bg-blue-500/20 border-blue-400 text-blue-300'
                            : 'bg-[#172138] border-[#273554] hover:border-blue-400/60 text-slate-300'
                        }`}
                      >
                        <PenLine className="w-2.5 h-2.5" />
                      </button>
                      <button
                        type="button"
                        onClick={handleCopyDraft}
                        title="Copy report"
                        className="w-5 h-5 rounded bg-[#172138] border border-[#273554] hover:border-blue-400/60 flex items-center justify-center text-slate-300"
                      >
                        <Copy className="w-2.5 h-2.5" />
                      </button>
                    </div>
                  </div>
                </div>
              </section>

              {/* ================= CARD 4: REVIEWER A ================= */}
              <section
                style={{ left: 820, top: 68, width: 222, height: 340 }}
                className={`absolute rounded-2xl border border-[#EA7A45]/75 bg-[#0D1322]/92 backdrop-blur-md p-3.5 flex flex-col justify-between shadow-[0_0_28px_rgba(234,122,69,0.16),inset_0_1px_0_rgba(234,122,69,0.22)] transition-opacity ${
                  isAgentHighlighted('reviewer a checklist approved review')
                    ? 'opacity-100'
                    : 'opacity-35'
                }`}
              >
                <div className="relative">
                  <div className="flex items-start justify-between">
                    <div className="flex items-center gap-2.5">
                      <div className="w-8 h-8 rounded-lg bg-[#3A2218] border border-[#FB923C]/50 flex items-center justify-center text-[#FB923C] shadow-[0_0_12px_rgba(251,146,60,0.28)]">
                        <BrainCircuit className="w-4 h-4" />
                      </div>
                      <div>
                        <div className="text-[11px] font-bold tracking-wide text-white leading-tight">
                          REVIEWER A
                        </div>
                        <div className="text-[10px] font-medium text-[#FB923C] mt-0.5">
                          Finalizing
                        </div>
                      </div>
                    </div>
                    <button
                      type="button"
                      onClick={() => setOpenCardMenu(openCardMenu === 'decision' ? null : 'decision')}
                      className="text-[#7E8AA3] hover:text-white p-0.5 rounded"
                    >
                      <MoreHorizontal className="w-4 h-4" />
                    </button>
                  </div>

                  {openCardMenu === 'decision' && (
                    <div className="absolute right-0 top-7 w-36 rounded-lg border border-[#2B3B5E] bg-[#0E1629] p-1 shadow-xl z-30 text-[10.5px]">
                      <button
                        type="button"
                        onClick={() => {
                          setChecklist((prev) => prev.map((c) => ({ ...c, checked: true })));
                          setFinalChoice('approved');
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-emerald-300"
                      >
                        Approve All Checks
                      </button>
                      <button
                        type="button"
                        onClick={() => {
                          setFinalChoice('review');
                          setOpenCardMenu(null);
                        }}
                        className="w-full text-left px-2 py-1 rounded hover:bg-white/[0.06] text-orange-300"
                      >
                        Flag for Review
                      </button>
                    </div>
                  )}

                  <div className="mt-2.5">
                    <div className="flex items-center justify-between text-[9px] font-semibold tracking-wider text-[#94A3B8] uppercase">
                      <span>MAKING SELECTION</span>
                      <span className="text-slate-300">{Math.round(decisionProgress)}%</span>
                    </div>
                    <div className="mt-1 h-1.5 w-full rounded-full bg-[#192236] overflow-hidden">
                      <div
                        className="h-full rounded-full bg-gradient-to-r from-[#EA580C] to-[#FB923C] shadow-[0_0_8px_#FB923C] transition-all duration-150"
                        style={{ width: `${decisionProgress}%` }}
                      />
                    </div>
                  </div>
                </div>

                <div className="rounded-lg border border-[#232D45] bg-[#101728]/90 px-2.5 py-1.5 space-y-1">
                  <div className="text-[9.5px] font-semibold text-slate-200">Checklist</div>
                  {checklist.map((item) => (
                    <button
                      key={item.id}
                      type="button"
                      onClick={() => toggleChecklistItem(item.id)}
                      className="w-full flex items-center justify-between text-[9.5px] text-slate-300 hover:text-white"
                    >
                      <span className="flex items-center gap-1.5">
                        <span
                          className={`w-3 h-3 rounded-[3px] flex items-center justify-center border ${
                            item.checked
                              ? 'bg-emerald-500/20 border-emerald-400 text-emerald-400'
                              : 'border-[#3B4866] bg-transparent'
                          }`}
                        >
                          {item.checked && <Check className="w-2.5 h-2.5 stroke-[3]" />}
                        </span>
                        <span>{item.label}</span>
                      </span>
                      <Check
                        className={`w-3 h-3 ${
                          item.checked ? 'text-emerald-400' : 'text-emerald-400/50'
                        }`}
                      />
                    </button>
                  ))}
                </div>

                <div className="rounded-lg border border-[#232D45] bg-[#101728]/90 px-2.5 py-1.5">
                  <div className="text-[9.5px] font-semibold text-slate-200">Decision Metrics</div>
                  <div className="text-[9.5px] mt-0.5">
                    <span className={finalChoice === 'approved' ? 'text-emerald-400 font-medium' : 'text-orange-300 font-medium'}>
                      {finalChoice === 'approved' ? 'Approved' : 'Pending Review'}
                    </span>{' '}
                    <span className="text-[#8C98B0]">→ Review checks</span>
                  </div>
                </div>

                <div className="px-1">
                  <div className="text-[9.5px] font-semibold text-slate-200">Rule Summary</div>
                  <div className="text-[9px] text-[#8C98B0] mt-0.5">
                    Rule check → Review status
                  </div>
                </div>

                <div className="rounded-lg border border-[#232D45] bg-[#101728]/90 px-2.5 py-1.5 space-y-1.5">
                  <div className="text-[9.5px] font-semibold text-slate-200">Final Choices</div>
                  <button
                    type="button"
                    onClick={() => {
                      setFinalChoice('approved');
                      showToast('Decision set to Approved');
                    }}
                    className={`w-full flex items-center gap-2 px-2 py-1 rounded-md text-[10px] font-medium border transition-all ${
                      finalChoice === 'approved'
                        ? 'bg-[#12322A] border-[#22D39A]/60 text-[#34D399]'
                        : 'bg-[#131B2D] border-[#26324E] text-slate-400'
                    }`}
                  >
                    <span className="w-3 h-3 rounded-full bg-emerald-400/20 border border-emerald-400 flex items-center justify-center">
                      <Check className="w-2 h-2 stroke-[3]" />
                    </span>
                    <span>Approved</span>
                  </button>
                  <button
                    type="button"
                    onClick={() => {
                      setFinalChoice('review');
                      showToast('Decision set to Review Required');
                    }}
                    className={`w-full flex items-center gap-2 px-2 py-1 rounded-md text-[10px] font-medium border transition-all ${
                      finalChoice === 'review'
                        ? 'bg-[#362319] border-[#FB923C]/70 text-[#FDBA74]'
                        : 'bg-[#261D19]/75 border-[#593A2B]/60 text-[#D69E7E]'
                    }`}
                  >
                    <span className="w-3 h-3 rounded-full border border-[#FB923C]" />
                    <span>Review Required</span>
                  </button>
                </div>
              </section>

              {/* ================= CARD 5: OUTPUT PANEL ================= */}
              <aside
                style={{ left: 1086, top: 18, width: 252, height: 446 }}
                className={`absolute rounded-[18px] border border-[#6EE7D7]/65 bg-[#0D1524]/94 backdrop-blur-md p-3.5 flex flex-col justify-between shadow-[0_0_32px_rgba(94,234,212,0.16),inset_0_1px_0_rgba(165,243,252,0.22)] transition-opacity ${
                  isAgentHighlighted('output final answer findings sources prompt')
                    ? 'opacity-100'
                    : 'opacity-35'
                }`}
              >
                <div className="flex flex-col gap-2.5 overflow-hidden">
                  {/* Title */}
                  <div className="flex items-center justify-between">
                    <span className="text-[13px] font-semibold tracking-[0.04em] text-white uppercase">
                      OUTPUT
                    </span>
                  </div>

                  {/* Status Badges */}
                  <div className="flex items-center gap-1.5 flex-wrap">
                    <span
                      className={`inline-flex items-center px-2 py-0.5 rounded text-[8.5px] font-semibold tracking-wider uppercase border transition-colors ${
                        !isOutputReady
                          ? 'bg-[#17253B] border-blue-400/40 text-blue-300 animate-pulse'
                          : finalChoice === 'approved'
                            ? 'bg-[#0F352B] border-[#34D399]/50 text-[#34D399]'
                            : 'bg-[#362319] border-[#FB923C]/50 text-[#FDBA74]'
                      }`}
                    >
                      {!isOutputReady
                        ? 'SYNTHESIZING ANSWER'
                        : finalChoice === 'approved'
                          ? 'FINAL ANSWER READY'
                          : 'REVIEW REQUIRED'}
                    </span>
                    <span className="inline-flex items-center px-2 py-0.5 rounded bg-[#1B2336] border border-[#334155]/70 text-[8px] font-medium tracking-wider uppercase text-[#94A3B8]">
                      SAMPLE OUTPUT
                    </span>
                  </div>

                  {/* Demo Notice */}
                  <p className="text-[9.5px] leading-[1.3] text-amber-300/90">
                    {context.demoNotice}
                  </p>

                  {/* PROMPT Box */}
                  <div className="rounded-lg border border-[#2A3752] bg-[#162033]/85 px-2.5 py-2">
                    <div className="text-[8.5px] font-semibold tracking-[0.08em] text-[#8C98B0] uppercase">
                      PROMPT
                    </div>
                    <p className="mt-1 text-[10.5px] leading-[1.4] text-slate-100 select-text">
                      {context.prompt}
                    </p>
                  </div>

                  {/* ANSWER Section */}
                  <div>
                    <div className="text-[8.5px] font-semibold tracking-[0.08em] text-[#8C98B0] uppercase">
                      ANSWER
                    </div>
                    {isOutputReady ? (
                      <p className="mt-1 text-[10px] leading-[1.48] text-slate-200 select-text">
                        {renderAnswerWithBadges(context.finalAnswer)}
                      </p>
                    ) : (
                      <div className="mt-1.5 space-y-1.5 animate-pulse">
                        <div className="h-2.5 w-full rounded bg-[#1D283E]" />
                        <div className="h-2.5 w-11/12 rounded bg-[#1D283E]" />
                        <div className="h-2.5 w-4/5 rounded bg-[#1D283E]" />
                      </div>
                    )}
                  </div>

                  {/* KEY FINDINGS Section */}
                  <div>
                    <div className="text-[8.5px] font-semibold tracking-[0.08em] text-[#8C98B0] uppercase">
                      KEY FINDINGS
                    </div>
                    {isOutputReady ? (
                      <ol className="mt-1 space-y-1 text-[10px] leading-[1.38] text-slate-200 select-text">
                        {context.keyFindings.map((finding, idx) => (
                          <li key={idx}>
                            {idx + 1}. {finding}
                          </li>
                        ))}
                      </ol>
                    ) : (
                      <div className="mt-1.5 space-y-1.5 animate-pulse">
                        <div className="h-2 w-10/12 rounded bg-[#1D283E]" />
                        <div className="h-2 w-9/12 rounded bg-[#1D283E]" />
                        <div className="h-2 w-7/12 rounded bg-[#1D283E]" />
                      </div>
                    )}
                  </div>

                  {/* SOURCES Section */}
                  <div>
                    <div className="text-[8.5px] font-semibold tracking-[0.08em] text-[#8C98B0] uppercase">
                      SOURCES
                    </div>
                    <div className="mt-1.5 flex flex-wrap gap-1.5">
                      {context.sources.map((src, idx) => (
                        <button
                          key={idx}
                          type="button"
                          onClick={() => handleSelectSource(src.kind === 'chart' ? 'scan' : 'docs')}
                          className="inline-flex items-center gap-1 px-2 py-0.5 rounded-md border border-[#2C3A57] bg-[#162033]/90 hover:border-[#6EE7D7]/50 text-[9.5px] text-slate-200 transition-colors"
                        >
                          {src.kind === 'chart' ? (
                            <BarChart2 className="w-2.5 h-2.5 text-[#94A3B8]" />
                          ) : (
                            <FileText className="w-2.5 h-2.5 text-[#94A3B8]" />
                          )}
                          <span>{src.label}</span>
                        </button>
                      ))}
                    </div>
                  </div>
                </div>

                {/* Bottom Action Buttons */}
                <div className="pt-2 grid grid-cols-2 gap-2">
                  <button
                    type="button"
                    onClick={handleCopyAnswer}
                    className="h-8 rounded-lg border border-[#32415E] bg-[#1A2438] hover:bg-[#23304A] hover:border-[#6EE7D7]/50 text-[10.5px] font-medium text-slate-100 transition-all"
                  >
                    {copiedAnswer ? 'Copied!' : 'Copy answer'}
                  </button>
                  <button
                    type="button"
                    onClick={handleExportReport}
                    className="h-8 rounded-lg border border-[#32415E] bg-[#1A2438] hover:bg-[#23304A] hover:border-[#6EE7D7]/50 text-[10.5px] font-medium text-slate-100 transition-all"
                  >
                    {exported ? 'Exported!' : 'Export'}
                  </button>
                </div>
              </aside>
            </div>
          </div>
        </main>

        {/* Bottom Status Bar */}
        <footer className="relative z-20 h-8 shrink-0 px-5 border-t border-[#151D30] bg-[#080C16]/90 flex items-center justify-between text-[11px] text-[#8C96AC]">
          <div className="flex items-center gap-3">
            <span className="flex items-center gap-2">
              <span className="w-2 h-2 rounded-full bg-amber-400 shadow-[0_0_8px_#FBBF24]" />
              <span>Status: Demo mode, not connected</span>
            </span>
          </div>
          <div className="flex items-center gap-4">
            <button
              type="button"
              onClick={() => setReplaySeed((s) => s + 1)}
              className="hover:text-slate-200 transition-colors"
            >
              Replay Flow
            </button>
            <span>Demo data</span>
          </div>
        </footer>
      </div>
    </div>
  );
};
