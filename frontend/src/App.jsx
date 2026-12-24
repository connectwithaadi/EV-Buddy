
import { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import {
  BatteryCharging,
  CarFront,
  Zap,
  Wrench,
  MapPin,
  Sparkles,
  Send,
  Mic,
  SlidersHorizontal,
  Gauge,
  Clock3,
  BookOpen,
  Route,
  ChevronDown,
  Plus,
  X,
  ShieldCheck,
  PlugZap,
  CircleHelp,
  Leaf,
  LoaderCircle,
  Menu,
} from "lucide-react";

const API_URL = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

const features = [
  {
    title: "Battery Range",
    step: "01 · RANGE & BATTERY",
    description: "Calculate your estimated driving range using battery capacity and energy consumption.",
    icon: BatteryCharging,
    color: "text-rose-400",
    border: "border-rose-500/40",
    prompt: "Calculate my EV driving range. What information do you need?",
  },
  {
    title: "Charging Cost",
    step: "02 · ENERGY & COST",
    description: "Estimate charging expenses based on your electricity tariff and currency.",
    icon: Zap,
    color: "text-violet-400",
    border: "border-violet-500/40",
    prompt: "Help me calculate my electric vehicle charging cost.",
  },
  {
    title: "Charging Time",
    step: "03 · CHARGING",
    description: "Find out how long your EV might take to charge.",
    icon: Clock3,
    color: "text-amber-400",
    border: "border-amber-500/40",
    prompt: "Estimate my EV charging time. What details do you need?",
  },
  {
    title: "EV Troubleshooting",
    step: "04 · DIAGNOSTICS",
    description: "Understand warning messages and get safe initial troubleshooting guidance.",
    icon: Wrench,
    color: "text-emerald-400",
    border: "border-emerald-500/40",
    prompt: "Help me troubleshoot an issue with my electric vehicle.",
  },
  {
    title: "EV Knowledge",
    step: "05 · EXPLORE",
    description: "Explore batteries, EV technology, maintenance and electric mobility.",
    icon: BookOpen,
    color: "text-cyan-400",
    border: "border-cyan-500/40",
    prompt: "Explain how modern electric vehicle battery technology works.",
  },
];

const quizOptions = [
  "AIS-156 Amendment 5",
  "AIS-038",
  "AIS-004",
];

// Normalize Markdown that may arrive escaped from the backend.
function normalizeMarkdown(content) {
  if (typeof content !== "string") return "";

  return content
    .replace(/\\\*\\\*/g, "**")
    .replace(/\\\*/g, "*")
    .replace(/\\_/g, "_")
    .replace(/\\#/g, "#")
    .replace(/\\<br\s*\/?>/gi, "\n")
    .replace(/<br\s*\/?>/gi, "\n");
}

function AssistantMarkdown({ content }) {
  const markdown = normalizeMarkdown(content);

  return (
    <div className="ev-markdown break-words">
      <ReactMarkdown
        remarkPlugins={[remarkGfm]}
        components={{
          h1: ({ children }) => (
            <h1 className="mb-3 mt-5 text-xl font-bold text-white first:mt-0">
              {children}
            </h1>
          ),
          h2: ({ children }) => (
            <h2 className="mb-2 mt-5 text-lg font-bold text-white first:mt-0">
              {children}
            </h2>
          ),
          h3: ({ children }) => (
            <h3 className="mb-2 mt-4 text-base font-bold text-white first:mt-0">
              {children}
            </h3>
          ),
          p: ({ children }) => (
            <p className="mb-3 leading-7 last:mb-0">{children}</p>
          ),
          ul: ({ children }) => (
            <ul className="mb-3 ml-5 list-disc space-y-1">{children}</ul>
          ),
          ol: ({ children }) => (
            <ol className="mb-3 ml-5 list-decimal space-y-1">{children}</ol>
          ),
          li: ({ children }) => (
            <li className="pl-1 leading-7">{children}</li>
          ),
          strong: ({ children }) => (
            <strong className="font-bold text-white">{children}</strong>
          ),
          blockquote: ({ children }) => (
            <blockquote className="my-3 border-l-2 border-emerald-400 pl-4 text-slate-300">
              {children}
            </blockquote>
          ),
          table: ({ children }) => (
            <div className="my-4 overflow-x-auto rounded-lg border border-slate-700">
              <table className="w-full min-w-[520px] border-collapse text-left text-xs">
                {children}
              </table>
            </div>
          ),
          thead: ({ children }) => (
            <thead className="bg-slate-800/90 text-emerald-300">{children}</thead>
          ),
          th: ({ children }) => (
            <th className="border-b border-slate-700 px-3 py-3 font-semibold">
              {children}
            </th>
          ),
          td: ({ children }) => (
            <td className="border-b border-slate-700/70 px-3 py-3 align-top leading-6">
              {children}
            </td>
          ),
          code: ({ children, className }) => (
            <code className={`${className || ""} rounded bg-black/30 px-1.5 py-0.5 text-emerald-300`}>
              {children}
            </code>
          ),
          pre: ({ children }) => (
            <pre className="my-3 overflow-x-auto rounded-lg border border-slate-700 bg-[#080c13] p-3 text-xs leading-6">
              {children}
            </pre>
          ),
          a: ({ children, href }) => (
            <a
              href={href}
              target="_blank"
              rel="noreferrer"
              className="text-emerald-400 underline underline-offset-2 hover:text-emerald-300"
            >
              {children}
            </a>
          ),
          hr: () => <hr className="my-4 border-slate-700" />,
        }}
      >
        {markdown}
      </ReactMarkdown>
    </div>
  );
}

function App() {
  const [question, setQuestion] = useState("");
  const [messages, setMessages] = useState([]);
  const [loading, setLoading] = useState(false);
  const [settingsOpen, setSettingsOpen] = useState(false);
  const [mobileMenu, setMobileMenu] = useState(false);
  const [selectedAnswer, setSelectedAnswer] = useState("");
  const [showQuizResult, setShowQuizResult] = useState(false);

  const [vehicle, setVehicle] = useState({
    country: "India",
    currency: "INR",
    distance_unit: "km",
    consumption_unit: "kWh/100 km",
    temperature_unit: "Celsius",
    vehicle_make: "",
    vehicle_model: "",
    vehicle_year: "",
  });

  const updateVehicle = (key, value) => {
    setVehicle((previous) => ({
      ...previous,
      [key]: value,
    }));
  };

  const sendMessage = async (text = question) => {
    const userQuestion = text.trim();

    if (!userQuestion || loading) return;

    setQuestion("");
    setMessages((previous) => [
      ...previous,
      { role: "user", content: userQuestion },
    ]);

    setLoading(true);

    try {
      const response = await fetch(`${API_URL}/api/chat`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
        },
        body: JSON.stringify({
          question: userQuestion,
          vehicle_context: vehicle,
        }),
      });

      const data = await response.json();

      if (!response.ok) {
        throw new Error(
          data.detail || "EV Buddy could not process your request."
        );
      }

      setMessages((previous) => [
        ...previous,
        { role: "assistant", content: data.answer },
      ]);
    } catch (error) {
      setMessages((previous) => [
        ...previous,
        {
          role: "assistant",
          content: `I couldn't connect to EV Buddy right now. ${error.message}. Please check whether the FastAPI server is running.`,
          error: true,
        },
      ]);
    } finally {
      setLoading(false);
    }
  };

  const newConversation = () => {
    setMessages([]);
    setQuestion("");
    setLoading(false);
  };

  const handleSubmit = (event) => {
    event.preventDefault();
    sendMessage();
  };

  const vehicleName =
    `${vehicle.vehicle_make} ${vehicle.vehicle_model}`.trim() ||
    "Your EV Profile";

  const firstName = vehicle.vehicle_make || "EV Owner";

  return (
    <div className="min-h-screen overflow-x-hidden bg-[#07090d] text-slate-100">

      {/* BACKGROUND GRID */}
      <div className="pointer-events-none fixed inset-0 z-0 opacity-[0.12]"
        style={{
          backgroundImage:
            "linear-gradient(rgba(30,70,65,.35) 1px, transparent 1px), linear-gradient(90deg, rgba(30,70,65,.35) 1px, transparent 1px)",
          backgroundSize: "76px 76px",
          maskImage: "linear-gradient(to bottom, black, transparent 85%)",
        }}
      />

      <div className="pointer-events-none fixed left-1/2 top-0 z-0 h-[450px] w-[700px] -translate-x-1/2 rounded-full bg-emerald-500/[0.07] blur-[130px]" />

      {/* NAVBAR */}
      <header className="sticky top-0 z-40 border-b border-white/[0.08] bg-[#080b10]/90 backdrop-blur-xl">
        <div className="mx-auto flex h-[66px] max-w-[1440px] items-center justify-between px-5 md:px-10">

          <a href="#" className="flex items-center gap-2.5">
            <div className="flex h-9 w-9 items-center justify-center rounded-lg bg-emerald-400 text-black">
              <Zap size={22} fill="currentColor" />
            </div>
            <span className="text-xl font-extrabold tracking-tight">
              EV<span className="text-emerald-400">Buddy</span>
            </span>
          </a>

          <nav className="hidden items-center gap-9 text-[13px] text-slate-400 md:flex">
            <a href="#showcase" className="transition hover:text-emerald-400">Showcase</a>
            <a href="#charging" className="transition hover:text-emerald-400">Charging</a>
            <a href="#tools" className="transition hover:text-emerald-400">EV Tools</a>
            <a href="#knowledge" className="transition hover:text-emerald-400">Knowledge</a>
          </nav>

          <div className="flex items-center gap-3">
            <button
              onClick={() => setSettingsOpen(!settingsOpen)}
              className="hidden items-center gap-2 rounded-lg border border-white/10 px-3 py-2 text-xs text-slate-300 transition hover:border-emerald-400/50 md:flex"
            >
              <CarFront size={15} />
              My Vehicle
              <ChevronDown size={14} />
            </button>

            <button
              onClick={newConversation}
              className="hidden items-center gap-2 rounded-md bg-emerald-400 px-4 py-2.5 text-xs font-bold text-black transition hover:bg-emerald-300 sm:flex"
            >
              <Plus size={15} />
              New Chat
            </button>

            <button
              onClick={() => setMobileMenu(!mobileMenu)}
              className="rounded-lg border border-white/10 p-2 md:hidden"
            >
              {mobileMenu ? <X size={20} /> : <Menu size={20} />}
            </button>
          </div>
        </div>

        {mobileMenu && (
          <div className="border-t border-white/10 bg-[#0b1018] px-6 py-5 md:hidden">
            {["showcase", "charging", "tools", "knowledge"].map((item) => (
              <a
                key={item}
                href={`#${item}`}
                onClick={() => setMobileMenu(false)}
                className="block py-3 text-sm capitalize text-slate-300"
              >
                {item}
              </a>
            ))}
            <button onClick={() => setSettingsOpen(!settingsOpen)}
              className="mt-3 text-sm text-emerald-400">
              Vehicle Settings
            </button>
          </div>
        )}
      </header>

      <main className="relative z-10 mx-auto max-w-[1280px] px-5 pb-16 md:px-10">

        {/* VEHICLE SETTINGS */}
        {settingsOpen && (
          <section className="mb-8 mt-6 rounded-2xl border border-emerald-400/20 bg-[#0d131c] p-6 shadow-2xl">
            <div className="mb-6 flex items-center justify-between">
              <div>
                <h2 className="text-lg font-bold">Vehicle & Regional Preferences</h2>
                <p className="mt-1 text-xs text-slate-500">
                  Your details will be shared with EV Buddy when you ask a question.
                </p>
              </div>
              <button onClick={() => setSettingsOpen(false)}
                className="rounded-lg p-2 text-slate-400 hover:bg-white/10">
                <X size={19} />
              </button>
            </div>

            <div className="grid gap-5 sm:grid-cols-2 lg:grid-cols-3">
              {[
                ["vehicle_make", "Vehicle Make", "Tata, Tesla, BYD"],
                ["vehicle_model", "Vehicle Model", "Nexon EV, Model 3"],
                ["vehicle_year", "Model Year", "2025"],
                ["country", "Country / Region", "India"],
                ["currency", "Currency Code", "INR"],
              ].map(([key, label, placeholder]) => (
                <label key={key} className="space-y-2 text-xs text-slate-400">
                  {label}
                  <input
                    value={vehicle[key]}
                    placeholder={placeholder}
                    onChange={(e) => updateVehicle(key, e.target.value)}
                    className="w-full rounded-lg border border-white/10 bg-[#080c13] px-4 py-3 text-sm text-white outline-none transition focus:border-emerald-400"
                  />
                </label>
              ))}

              {[
                ["distance_unit", "Distance Unit", ["km", "miles"]],
                ["consumption_unit", "Consumption Unit", ["kWh/100 km", "mi/kWh"]],
                ["temperature_unit", "Temperature", ["Celsius", "Fahrenheit"]],
              ].map(([key, label, options]) => (
                <label key={key} className="space-y-2 text-xs text-slate-400">
                  {label}
                  <select
                    value={vehicle[key]}
                    onChange={(e) => updateVehicle(key, e.target.value)}
                    className="w-full rounded-lg border border-white/10 bg-[#080c13] px-4 py-3 text-sm text-white outline-none focus:border-emerald-400"
                  >
                    {options.map((option) => (
                      <option key={option}>{option}</option>
                    ))}
                  </select>
                </label>
              ))}
            </div>
          </section>
        )}

        {/* HERO */}
        <section id="showcase" className="grid items-center gap-12 pb-10 pt-14 lg:grid-cols-[1.8fr_0.9fr] lg:pt-16">

          <div>
            <div className="mb-5 inline-flex items-center gap-2 rounded-full border border-emerald-500/40 bg-emerald-500/[0.07] px-3 py-1.5 font-mono text-[9px] tracking-[2px] text-emerald-400">
              <span className="h-1.5 w-1.5 animate-pulse rounded-full bg-emerald-400" />
              AI AGENT FOR EV OWNERS
            </div>

            <h1 className="max-w-[760px] text-[42px] font-extrabold leading-[1.12] tracking-[-2px] sm:text-[55px] lg:text-[64px]">
              Ask anything about
              <br />
              your <span className="text-emerald-400">electric life.</span>
            </h1>

            <p className="mt-5 max-w-[610px] text-sm leading-7 text-slate-400 sm:text-[15px]">
              EV Buddy understands batteries, charging, faults and servicing.
              Ask anything about your electric vehicle and get intelligent,
              knowledge-grounded assistance.
            </p>

            <div className="mt-7 flex flex-wrap gap-3 text-[11px] text-slate-400">
              <span className="flex items-center gap-2"><ShieldCheck size={15} className="text-emerald-400" /> Safety-focused guidance</span>
              <span className="flex items-center gap-2"><Sparkles size={15} className="text-emerald-400" /> AI-powered assistance</span>
              <span className="flex items-center gap-2"><Leaf size={15} className="text-emerald-400" /> Built for EV owners</span>
            </div>
          </div>

          {/* PROFILE CARD */}
          <div className="rounded-2xl border border-slate-700/70 bg-gradient-to-br from-[#141c29] to-[#0b1019] p-6 shadow-2xl">
            <div className="font-mono text-[9px] tracking-[3px] text-slate-500">
              YOUR EV PROFILE
            </div>

            <div className="mt-6 flex items-center gap-4">
              <div className="flex h-14 w-14 items-center justify-center rounded-xl border border-emerald-400/30 bg-emerald-400/10 text-emerald-400">
                <CarFront size={31} />
              </div>
              <div>
                <h3 className="text-lg font-bold">{vehicleName}</h3>
                <p className="mt-1 text-[11px] text-emerald-400">
                  ● PROFILE ACTIVE
                </p>
              </div>
            </div>

            <div className="mt-6 h-px bg-white/10" />

            <div className="mt-5 grid grid-cols-2 gap-4">
              <div>
                <p className="text-[9px] tracking-wider text-slate-500">REGION</p>
                <p className="mt-2 text-sm font-semibold">{vehicle.country || "Not set"}</p>
              </div>
              <div>
                <p className="text-[9px] tracking-wider text-slate-500">CURRENCY</p>
                <p className="mt-2 text-sm font-semibold">{vehicle.currency || "Not set"}</p>
              </div>
              <div>
                <p className="text-[9px] tracking-wider text-slate-500">DISTANCE</p>
                <p className="mt-2 text-sm font-semibold">{vehicle.distance_unit}</p>
              </div>
              <div>
                <p className="text-[9px] tracking-wider text-slate-500">MODEL YEAR</p>
                <p className="mt-2 text-sm font-semibold">{vehicle.vehicle_year || "Not set"}</p>
              </div>
            </div>

            <button
              onClick={() => setSettingsOpen(true)}
              className="mt-6 flex w-full items-center justify-center gap-2 rounded-lg border border-emerald-400/30 py-3 text-xs font-semibold text-emerald-400 transition hover:bg-emerald-400/10"
            >
              <SlidersHorizontal size={15} />
              Configure Your Vehicle
            </button>
          </div>
        </section>

        {/* CHAT PANEL */}
        <section id="charging" className="scroll-mt-24">
          <div className="rounded-2xl border border-emerald-400/20 bg-[#0d121c]/95 p-5 shadow-[0_0_50px_rgba(0,230,160,0.045)] sm:p-7">

            <div className="mb-5 flex items-center justify-between gap-3">
              <div className="flex items-center gap-3">
                <div className="flex h-10 w-10 items-center justify-center rounded-lg bg-emerald-400/10 text-emerald-400">
                  <Zap size={21} />
                </div>
                <div>
                  <h2 className="text-sm font-bold">Ask EV Buddy</h2>
                  <p className="mt-1 text-[10px] text-slate-500">
                    AI-powered EV companion · Always ready
                  </p>
                </div>
              </div>

              <button onClick={newConversation}
                className="flex items-center gap-1.5 text-[10px] text-slate-500 transition hover:text-emerald-400">
                <Plus size={14} /> New chat
              </button>
            </div>

            {/* CONVERSATION */}
            {messages.length > 0 && (
              <div className="mb-5 max-h-[430px] space-y-4 overflow-y-auto pr-2">
                {messages.map((message, index) => (
                  <div
                    key={index}
                    className={`flex ${message.role === "user" ? "justify-end" : "justify-start"}`}
                  >
                    <div className={`max-w-[90%] rounded-xl px-4 py-3 text-sm leading-7 sm:max-w-[80%] ${
                      message.role === "user"
                        ? "rounded-br-sm border border-emerald-500/30 bg-emerald-500/10 text-slate-100"
                        : message.error
                          ? "border border-rose-500/30 bg-rose-500/5 text-rose-200"
                          : "rounded-bl-sm border border-slate-700 bg-[#141c29] text-slate-200"
                    }`}>
                      <p className="mb-2 text-[10px] font-bold text-emerald-400">
                        {message.role === "user" ? "YOU" : "⚡ EV BUDDY"}
                      </p>
                      {message.role === "assistant" && !message.error ? (
                        <AssistantMarkdown content={message.content} />
                      ) : (
                        <div className="whitespace-pre-wrap break-words">
                          {message.content}
                        </div>
                      )}
                    </div>
                  </div>
                ))}

                {loading && (
                  <div className="flex items-center gap-3 rounded-xl border border-slate-700 bg-[#141c29] px-4 py-4 text-xs text-slate-400">
                    <LoaderCircle size={16} className="animate-spin text-emerald-400" />
                    EV Buddy is thinking...
                  </div>
                )}
              </div>
            )}

            {messages.length === 0 && (
              <div className="mb-5 flex items-center gap-3 rounded-lg border border-dashed border-slate-700/70 px-4 py-4 text-xs text-slate-500">
                <Sparkles size={16} className="shrink-0 text-emerald-400" />
                Start a conversation. Ask about your battery, charging, range or anything EV-related.
              </div>
            )}

            <form onSubmit={handleSubmit} className="flex items-center gap-2">
              <div className="flex h-12 flex-1 items-center gap-3 rounded-lg border border-slate-700 bg-[#080c13] px-4 transition focus-within:border-emerald-400/60">
                <Mic size={17} className="shrink-0 text-slate-500" />
                <input
                  value={question}
                  onChange={(e) => setQuestion(e.target.value)}
                  placeholder="Ask anything about your electric vehicle..."
                  disabled={loading}
                  className="w-full bg-transparent text-xs text-white outline-none placeholder:text-slate-600 sm:text-sm"
                />
              </div>

              <button
                type="submit"
                disabled={loading || !question.trim()}
                className="flex h-12 w-12 shrink-0 items-center justify-center rounded-lg bg-emerald-400 text-black transition hover:bg-emerald-300 disabled:cursor-not-allowed disabled:opacity-40"
              >
                <Send size={19} />
              </button>
            </form>

            <p className="mt-3 text-[9px] text-slate-600">
              EV Buddy provides AI-generated information. Always follow your vehicle manufacturer's safety instructions.
            </p>
          </div>
        </section>

        {/* FEATURES */}
        <section id="tools" className="scroll-mt-24 pt-5">
          <div className="mb-5 flex items-center justify-between">
            <div className="font-mono text-[10px] tracking-[2px] text-slate-500">
              YOUR EV JOURNEY · 5 CAPABILITIES
            </div>
            <span className="text-[10px] text-emerald-400">EXPLORE TOOLS ↗</span>
          </div>

          <div className="grid gap-3 sm:grid-cols-2 lg:grid-cols-5">
            {features.map((feature) => {
              const Icon = feature.icon;

              return (
                <article
                  key={feature.title}
                  className="group flex flex-col rounded-xl border border-slate-800 bg-gradient-to-br from-[#111824] to-[#0a0e16] p-5 transition duration-300 hover:-translate-y-1 hover:border-emerald-400/40 hover:shadow-[0_10px_40px_rgba(0,230,160,0.06)]"
                >
                  <div className={`mb-5 flex h-10 w-10 items-center justify-center rounded-full border ${feature.border} ${feature.color}`}>
                    <Icon size={20} />
                  </div>

                  <p className="font-mono text-[8px] tracking-wider text-slate-500">
                    {feature.step}
                  </p>

                  <h3 className="mt-3 text-[14px] font-bold text-slate-100">
                    {feature.title}
                  </h3>

                  <p className="mt-2 flex-1 text-[10px] leading-5 text-slate-400">
                    {feature.description}
                  </p>

                  <button
                    onClick={() => sendMessage(feature.prompt)}
                    disabled={loading}
                    className="mt-5 flex items-center justify-between border-t border-white/[0.07] pt-3 text-[10px] font-semibold text-emerald-400 transition group-hover:text-emerald-300 disabled:opacity-40"
                  >
                    Explore tool <span>→</span>
                  </button>
                </article>
              );
            })}
          </div>
        </section>

        {/* LOWER INFORMATION */}
        <section id="knowledge" className="grid gap-4 pt-7 md:grid-cols-2">

          {/* QUIZ */}
          <div className="rounded-xl border border-slate-800 bg-[#0d121c] p-6">
            <div className="mb-4 flex items-center gap-2 font-mono text-[9px] tracking-[2px] text-violet-400">
              <Sparkles size={14} /> DAILY EV QUIZ
            </div>

            <h3 className="text-sm font-bold leading-6">
              Which Indian standard addresses safety requirements for traction batteries in electric vehicles?
            </h3>

            <div className="mt-5 space-y-2">
              {quizOptions.map((option) => (
                <button
                  key={option}
                  onClick={() => {
                    setSelectedAnswer(option);
                    setShowQuizResult(false);
                  }}
                  className={`w-full rounded-md border px-3 py-3 text-left text-xs transition ${
                    selectedAnswer === option
                      ? "border-emerald-400 bg-emerald-400/10 text-emerald-300"
                      : "border-slate-700 text-slate-300 hover:border-slate-500"
                  }`}
                >
                  {option}
                </button>
              ))}
            </div>

            <button
              disabled={!selectedAnswer}
              onClick={() => setShowQuizResult(true)}
              className="mt-4 rounded-lg bg-emerald-400 px-4 py-2.5 text-xs font-bold text-black disabled:opacity-40"
            >
              Check answer
            </button>

            {showQuizResult && (
              <p className="mt-3 text-xs text-amber-300">
                This quiz needs a verified answer key before scoring. Let's verify the relevant standard rather than guess.
              </p>
            )}
          </div>

          {/* SAFETY CARD */}
          <div className="relative overflow-hidden rounded-xl border border-slate-800 bg-[#0d121c] p-6">
            <div className="mb-4 flex items-center gap-2 font-mono text-[9px] tracking-[2px] text-emerald-400">
              <ShieldCheck size={15} /> EV SAFETY & KNOWLEDGE
            </div>

            <h3 className="text-lg font-bold">
              Smarter EV ownership starts with better knowledge.
            </h3>

            <p className="mt-3 text-xs leading-6 text-slate-400">
              Understand battery health, charging behaviour, maintenance and common warning messages with EV Buddy.
            </p>

            <button
              onClick={() => sendMessage("What are the most important EV battery safety practices every owner should know?")}
              className="mt-6 flex items-center gap-2 text-xs font-bold text-emerald-400 hover:text-emerald-300"
            >
              Explore EV safety <span>→</span>
            </button>

            <div className="pointer-events-none absolute -bottom-8 -right-5 opacity-[0.07]">
              <BatteryCharging size={180} />
            </div>
          </div>
        </section>

        {/* FOOTER */}
        <footer className="mt-14 border-t border-white/[0.08] pt-8">
          <div className="flex flex-col items-center justify-between gap-5 text-center sm:flex-row sm:text-left">
            <div>
              <div className="flex items-center justify-center gap-2 text-lg font-extrabold sm:justify-start">
                <Zap size={20} className="text-emerald-400" />
                EV<span className="text-emerald-400">Buddy</span>
              </div>
              <p className="mt-2 text-[10px] text-slate-500">
                Your Intelligent Electric Vehicle Companion.
              </p>
            </div>

            <div className="flex flex-wrap justify-center gap-5 text-[10px] text-slate-500">
              <a href="#showcase" className="hover:text-emerald-400">Home</a>
              <a href="#charging" className="hover:text-emerald-400">AI Assistant</a>
              <a href="#tools" className="hover:text-emerald-400">EV Tools</a>
              <a href="#knowledge" className="hover:text-emerald-400">Knowledge</a>
            </div>

            <div className="text-[9px] text-slate-600">
              POWERED BY AI · BUILT FOR THE ELECTRIC FUTURE
            </div>
          </div>
        </footer>

      </main>
    </div>
  );
}

export default App;
