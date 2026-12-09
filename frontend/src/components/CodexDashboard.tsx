import React, { useRef, useState } from 'react';
import { ArrowUp, Check, Code2, Hammer, Plus } from 'lucide-react';
import { ActionModeId } from '../utils/promptAnalyzer';

interface CodexDashboardProps {
  initialPrompt?: string;
  onSubmitPrompt: (prompt: string, mode: ActionModeId, space: string) => void;
  hasPreviousRun?: boolean;
  onOpenPreviousRun?: () => void;
}

interface ActionCard {
  id: ActionModeId;
  title: string;
  description: string;
  samplePrompt: string;
  icon: React.ReactNode;
}

const ACTION_CARDS: ActionCard[] = [
  {
    id: 'explore',
    title: 'Explore code',
    description: 'Understand an unfamiliar system',
    samplePrompt: 'Review the Q3 financial report and check every figure.',
    icon: <Code2 className="w-3.5 h-3.5" />,
  },
  {
    id: 'build',
    title: 'Build a feature',
    description: 'Ship a focused implementation',
    samplePrompt: 'Verify Q3 revenue and operating expenses against source filings.',
    icon: <Plus className="w-4 h-4" />,
  },
  {
    id: 'review',
    title: 'Review changes',
    description: 'Find risks before release',
    samplePrompt: 'Check calculation accuracy and flag unverified Q3 claims.',
    icon: <Check className="w-3.5 h-3.5" />,
  },
  {
    id: 'plan',
    title: 'Plan the work',
    description: 'Turn an idea into clear steps',
    samplePrompt: 'Audit Q3 filings, recalculate margins, and summarize verified sources.',
    icon: <Hammer className="w-3.5 h-3.5" />,
  },
];

const PRIMARY_NAV = ['Tasks', 'Skills', 'Automations'] as const;
const PROJECT_SPACES = ['Q3 Audit', 'Source Review', 'Report Drafts'] as const;
const TOOLS_NAV = ['Terminal', 'Code review'] as const;

export const CodexDashboard: React.FC<CodexDashboardProps> = ({
  initialPrompt = '',
  onSubmitPrompt,
  hasPreviousRun = false,
  onOpenPreviousRun,
}) => {
  const [prompt, setPrompt] = useState(initialPrompt);
  const [selectedMode, setSelectedMode] = useState<ActionModeId>('explore');
  const [activeNav, setActiveNav] = useState<string>('Tasks');
  const [selectedSpace, setSelectedSpace] = useState<string>('Q3 Audit');
  const textareaRef = useRef<HTMLTextAreaElement>(null);

  const handleNewTask = () => {
    setPrompt('');
    setActiveNav('Tasks');
    textareaRef.current?.focus();
  };

  const handleCardClick = (card: ActionCard) => {
    setSelectedMode(card.id);
    if (!prompt.trim()) {
      setPrompt(card.samplePrompt);
    }
    textareaRef.current?.focus();
  };

  const handleSubmit = (e?: React.FormEvent) => {
    e?.preventDefault();
    onSubmitPrompt(prompt, selectedMode, selectedSpace);
  };

  const handleKeyDown = (e: React.KeyboardEvent<HTMLTextAreaElement>) => {
    if (e.key === 'Enter' && !e.shiftKey) {
      e.preventDefault();
      handleSubmit();
    }
  };

  return (
    <div className="flex h-screen w-screen overflow-hidden bg-[#12151B] text-slate-100 select-none">
      {/* Left Sidebar */}
      <aside className="w-[228px] shrink-0 bg-[#14171D] border-r border-white/[0.06] flex flex-col justify-between">
        <div className="p-4 flex flex-col gap-5">
          {/* Brand Header */}
          <div className="flex items-center gap-2.5 px-1 pt-0.5">
            <div
              className="w-7 h-7 rounded-[7px] shadow-[0_0_16px_rgba(234,179,68,0.35)]"
              style={{
                background: 'linear-gradient(135deg, #F8CB66 0%, #DA9B30 55%, #8A5D16 100%)',
              }}
            />
            <span className="text-[15px] font-semibold tracking-tight text-[#F3F4F6]">SYNAPSE</span>
          </div>

          {/* + New task Button */}
          <button
            type="button"
            onClick={handleNewTask}
            className="w-full h-10 rounded-[10px] border border-[#84662D]/80 bg-[#1C1D1F]/90 hover:border-[#E8B349] hover:bg-[#24211A] transition-all flex items-center justify-center gap-2 text-[13px] font-medium text-[#E5E7EB] shadow-[inset_0_1px_0_rgba(255,255,255,0.04)]"
          >
            <Plus className="w-3.5 h-3.5 text-[#E8B349]" />
            <span>New task</span>
          </button>

          {/* Primary Nav */}
          <nav className="flex flex-col gap-1">
            {PRIMARY_NAV.map((item) => {
              const isActive = activeNav === item;
              return (
                <button
                  key={item}
                  type="button"
                  onClick={() => setActiveNav(item)}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] font-medium transition-all ${
                    isActive
                      ? 'bg-gradient-to-r from-[#D49E3C]/20 via-[#D49E3C]/8 to-transparent border border-[#D49E3C]/30 text-[#F9FAFB]'
                      : 'border border-transparent text-[#9CA3AF] hover:text-slate-200 hover:bg-white/[0.03]'
                  }`}
                >
                  <span
                    className={`w-1.5 h-1.5 rounded-full border ${
                      isActive ? 'border-[#EAB344] bg-[#EAB344]/30' : 'border-[#6B7280]'
                    }`}
                  />
                  <span>{item}</span>
                </button>
              );
            })}
          </nav>

          {/* PROJECT SPACE */}
          <div className="flex flex-col gap-1.5 pt-1">
            <div className="px-3 text-[10px] font-semibold tracking-[0.14em] text-[#6B7280] uppercase">
              PROJECT SPACE
            </div>
            <div className="flex flex-col gap-0.5">
              {PROJECT_SPACES.map((space) => {
                const isSelected = selectedSpace === space;
                return (
                  <button
                    key={space}
                    type="button"
                    onClick={() => setSelectedSpace(space)}
                    className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] transition-all ${
                      isSelected
                        ? 'text-[#F3F4F6] bg-white/[0.04]'
                        : 'text-[#9CA3AF] hover:text-slate-200 hover:bg-white/[0.02]'
                    }`}
                  >
                    <span
                      className={`w-1.5 h-1.5 rounded-full border ${
                        isSelected ? 'border-[#EAB344]' : 'border-[#6B7280]'
                      }`}
                    />
                    <span>{space}</span>
                  </button>
                );
              })}
            </div>
          </div>

          {/* TOOLS */}
          <div className="flex flex-col gap-1.5 pt-1">
            <div className="px-3 text-[10px] font-semibold tracking-[0.14em] text-[#6B7280] uppercase">
              TOOLS
            </div>
            <div className="flex flex-col gap-0.5">
              {TOOLS_NAV.map((tool) => (
                <button
                  key={tool}
                  type="button"
                  onClick={() => setActiveNav(tool)}
                  className={`w-full flex items-center gap-2.5 px-3 py-2 rounded-lg text-[13px] transition-all ${
                    activeNav === tool
                      ? 'text-[#F3F4F6] bg-white/[0.04]'
                      : 'text-[#9CA3AF] hover:text-slate-200 hover:bg-white/[0.02]'
                  }`}
                >
                  <span className="w-1.5 h-1.5 rounded-full border border-[#6B7280]" />
                  <span>{tool}</span>
                </button>
              ))}
            </div>
          </div>
        </div>

        {/* User Footer */}
        <div className="px-4 py-3.5 border-t border-white/[0.06] flex items-center gap-2.5">
          <div className="w-7 h-7 rounded-full border border-[#D49E3C]/55 bg-[#1B1E25] flex items-center justify-center text-[10px] font-semibold text-[#EAB344]">
            DU
          </div>
          <span className="text-[13px] font-medium text-[#9CA3AF]">Demo User</span>
        </div>
      </aside>

      {/* Main Content */}
      <main className="relative flex-1 flex flex-col overflow-hidden bg-[#11141A]">
        {/* Top Window Chrome */}
        <header className="relative z-20 h-11 shrink-0 px-5 flex items-center justify-between bg-[#13161C]/95 border-b border-white/[0.06]">
          <div className="flex items-center gap-2">
            <span className="w-2.5 h-2.5 rounded-full bg-[#EAB344]" />
            <span className="w-2.5 h-2.5 rounded-full bg-[#4B5563]" />
            <span className="w-2.5 h-2.5 rounded-full bg-[#4B5563]" />
          </div>

          <div className="flex items-center gap-2">
            <span className="inline-flex items-center px-2.5 h-6 rounded bg-amber-500/10 border border-amber-400/35 text-[10px] font-semibold tracking-wider text-amber-300 uppercase">
              DEMO DATA
            </span>
            {hasPreviousRun && onOpenPreviousRun && (
              <button
                type="button"
                onClick={onOpenPreviousRun}
                title="View SYNAPSE Flow"
                className="px-2.5 h-7 rounded-md border border-[#D49E3C]/40 bg-[#1E1C17] text-[11px] font-medium text-[#EAB344] hover:bg-[#2A251B] transition-colors mr-1"
              >
                Open Flow
              </button>
            )}
            <button
              type="button"
              aria-label="Layout panel"
              className="w-7 h-7 rounded-md border border-white/10 bg-white/[0.02] hover:border-white/20 transition-colors"
            />
            <button
              type="button"
              aria-label="Inspector panel"
              className="w-7 h-7 rounded-md border border-white/10 bg-white/[0.02] hover:border-white/20 transition-colors"
            />
          </div>
        </header>

        {/* Cityscape Background Layer */}
        <div className="relative flex-1 flex items-center justify-center overflow-hidden">
          <img
            src="/images/vertical-city-bg.jpg"
            alt=""
            className="absolute inset-0 w-full h-full object-cover object-center opacity-45 scale-105 pointer-events-none"
          />
          <div
            className="absolute inset-0 pointer-events-none"
            style={{
              background:
                'radial-gradient(circle at 55% 45%, rgba(28, 28, 34, 0.42) 0%, rgba(14, 17, 23, 0.82) 68%, rgba(11, 13, 18, 0.96) 100%)',
            }}
          />
          <div className="absolute inset-0 codex-dot-grid opacity-55 pointer-events-none" />

          {/* Center Hero Content */}
          <div className="relative z-10 w-full max-w-[760px] px-6 py-8 flex flex-col">
            {/* Top Tag Pill */}
            <div>
              <span className="inline-flex items-center px-3.5 py-1 rounded-full border border-[#D49E3C]/40 bg-[#15181F]/85 text-[10px] font-semibold tracking-[0.16em] text-[#E9B54C] uppercase shadow-[0_0_20px_rgba(234,179,68,0.08)]">
                SYNAPSE / MULTI-AGENT STUDIO
              </span>
            </div>

            {/* Hero Display Title */}
            <h1 className="mt-4 font-display text-[50px] sm:text-[62px] font-extrabold leading-[0.95] tracking-[-0.01em] uppercase text-white drop-shadow-sm">
              WHAT WILL YOU <span className="text-[#F1B94B]">BUILD TONIGHT?</span>
            </h1>

            {/* Subtitle */}
            <p className="mt-2.5 text-[11px] font-semibold tracking-[0.2em] text-[#A2AAB8] uppercase">
              A TEAM OF AI AGENTS THAT HAS TO SHOW ITS WORK
            </p>

            {/* 4 Action Cards */}
            <div className="mt-7 grid grid-cols-2 md:grid-cols-4 gap-3.5">
              {ACTION_CARDS.map((card) => {
                const isSelected = selectedMode === card.id;
                return (
                  <button
                    key={card.id}
                    type="button"
                    onClick={() => handleCardClick(card)}
                    className={`group text-left rounded-xl p-4 transition-all duration-200 backdrop-blur-md flex flex-col justify-between min-h-[138px] ${
                      isSelected
                        ? 'border border-[#DDA43B]/80 bg-gradient-to-b from-[#25221B]/90 to-[#161920]/92 shadow-[0_0_24px_rgba(234,179,68,0.14)]'
                        : 'border border-white/10 bg-[#171A22]/82 hover:border-[#DDA43B]/45 hover:bg-[#1C1F27]/88'
                    }`}
                  >
                    <div className="w-8 h-8 rounded-full border border-[#D49E3C]/40 bg-[#2A2419]/85 flex items-center justify-center text-[#EAB344] group-hover:scale-105 transition-transform">
                      {card.icon}
                    </div>

                    <div className="mt-4">
                      <div className="text-[13.5px] font-semibold text-[#F3F4F6] tracking-tight">
                        {card.title}
                      </div>
                      <div className="mt-1 text-[11.5px] leading-[1.45] text-[#9CA3AF]">
                        {card.description}
                      </div>
                    </div>
                  </button>
                );
              })}
            </div>

            {/* Prompt Input Box */}
            <form
              onSubmit={handleSubmit}
              className="mt-4 rounded-[14px] border border-[#D49E3C]/50 bg-[#181C24]/90 backdrop-blur-md p-4 shadow-[0_12px_36px_rgba(0,0,0,0.45),0_0_24px_rgba(234,179,68,0.08)] focus-within:border-[#F1B94B]/80 focus-within:shadow-[0_12px_36px_rgba(0,0,0,0.5),0_0_28px_rgba(234,179,68,0.16)] transition-all"
            >
              <textarea
                ref={textareaRef}
                value={prompt}
                onChange={(e) => setPrompt(e.target.value)}
                onKeyDown={handleKeyDown}
                rows={2}
                placeholder="Ask SYNAPSE to check figures, verify sources, or draft a report..."
                className="w-full resize-none bg-transparent text-[14px] text-[#F3F4F6] placeholder:text-[#8E96A5] focus:outline-none leading-relaxed select-text"
              />

              <div className="mt-3 flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <button
                    type="button"
                    aria-label="Attach context"
                    onClick={() => textareaRef.current?.focus()}
                    className="w-7 h-7 rounded-md border border-white/10 bg-white/[0.02] hover:border-white/25 transition-colors"
                  />
                  <button
                    type="button"
                    aria-label="Select workspace"
                    onClick={() => textareaRef.current?.focus()}
                    className="w-7 h-7 rounded-md border border-white/10 bg-white/[0.02] hover:border-white/25 transition-colors"
                  />
                </div>

                <div className="flex items-center gap-3">
                  <span className="text-[12px] font-medium text-[#9CA3AF]">GPT-5.6 · High</span>
                  <button
                    type="submit"
                    aria-label="Run prompt in SYNAPSE Flow"
                    className="w-8 h-8 rounded-full bg-[#EBB344] hover:bg-[#F5C45E] active:scale-95 text-[#14171D] flex items-center justify-center shadow-[0_0_16px_rgba(235,179,68,0.4)] transition-all"
                  >
                    <ArrowUp className="w-4 h-4 stroke-[2.5]" />
                  </button>
                </div>
              </div>
            </form>
          </div>

          {/* Bottom-Right Badge */}
          <div className="absolute bottom-4 right-5 z-10 px-3.5 py-1.5 rounded-lg border border-white/10 bg-[#171A21]/90 backdrop-blur-md text-[10px] font-semibold tracking-[0.12em] text-[#9CA3AF] uppercase">
            DESIGN PREVIEW · DEMO DATA ONLY
          </div>
        </div>
      </main>
    </div>
  );
};
