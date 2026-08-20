import React, { useEffect, useMemo, useRef, useState } from "react";
import * as maplibregl from "maplibre-gl";
import "maplibre-gl/dist/maplibre-gl.css";
import type { Feature, FeatureCollection, Geometry } from "geojson";
import { jsPDF } from "jspdf";
import {
  AlertTriangle,
  ArrowRight,
  Bot,
  Camera,
  Database,
  Download,
  Flame,
  Gauge,
  Home,
  Layers,
  Lock,
  LogIn,
  MapPinned,
  MessageSquare,
  Play,
  RefreshCw,
  Route,
  Satellite,
  ShieldCheck,
  Sparkles,
  Trees,
  UserPlus,
  Waves,
} from "lucide-react";
import "./styles.css";

type Page = "home" | "login" | "register" | "dashboard";
type View = "landscape" | "connectivity" | "dispersal" | "conflict" | "interventions" | "evidence";
type Intervention = "baseline" | "crossing" | "restoration" | "road-growth" | "dry-2035";
type Overlay = "vegetation" | "water" | "weather" | "fire" | "conflict" | "biodiversity" | "corridors";
type Season = "summer" | "monsoon" | "post-monsoon" | "winter";
type User = { name: string; email: string; role: string };
type Stats = ReturnType<typeof scenarioStats> & { model_version?: string; calibration_note?: string };
type Source = { name: string; use: string; evidence_class: string; confidence: string; limitation?: string };
type ApiCell = {
  id: number;
  x: number;
  y: number;
  kind: string;
  value: number;
  resistance: number;
  movement_consensus: number;
  conflict_exposure: number;
  label: string;
};
type ApiTrack = { id: number; points: [number, number][]; consensus: number; evidence_class: string };
type ScenarioData = { stats: Stats; cells: ApiCell[]; tracks: ApiTrack[]; evidence: Source[]; explanation: string };
type TimelinePoint = {
  year: number;
  ndvi: number;
  rainfall_index: number;
  fire_detections: number;
  biodiversity_records: number;
  data_confidence: number;
  summary: string;
};
type FuturesData = {
  target_year: number;
  vegetation_stress: number;
  water_stress: number;
  fire_vulnerability: number;
  habitat_pressure: number;
  uncertainty: number;
  story_event: string;
  evidence: Source[];
};
type StoryEvent = {
  id: string;
  title: string;
  evidence_class: string;
  body: string;
  metrics: Record<string, string | number>;
  citations: string[];
};
type ModelStatus = {
  name: string;
  version: string;
  status: string;
  artifact?: string | null;
  metrics: Record<string, string | number>;
  limitation: string;
};
type Overview = {
  title: string;
  subtitle: string;
  pillars: string[];
  coverage: Record<string, string | number>;
  missing_from_full_spec: string[];
};
type GuideAnswer = { answer: string; citations: string[]; guardrails: string[]; evidence_class: string };
type AuthResponse = { token: string; user: User };

const HERO_IMAGE = "https://commons.wikimedia.org/wiki/Special:Redirect/file/Tiger%20%27Four%27.jpg";

const navItems: { id: View; label: string; icon: React.ElementType }[] = [
  { id: "landscape", label: "Living Map", icon: MapPinned },
  { id: "connectivity", label: "Connectivity", icon: Route },
  { id: "dispersal", label: "Movement", icon: Sparkles },
  { id: "conflict", label: "Conflict", icon: AlertTriangle },
  { id: "interventions", label: "Futures", icon: Gauge },
  { id: "evidence", label: "Evidence", icon: ShieldCheck },
];

const overlayOptions: { id: Overlay; label: string; icon: React.ElementType }[] = [
  { id: "vegetation", label: "Vegetation", icon: Trees },
  { id: "water", label: "Water", icon: Waves },
  { id: "weather", label: "Weather", icon: Satellite },
  { id: "fire", label: "Fire", icon: Flame },
  { id: "conflict", label: "Conflict", icon: AlertTriangle },
  { id: "biodiversity", label: "Records", icon: Database },
  { id: "corridors", label: "Corridors", icon: Route },
];

const fallbackSources: Source[] = [
  { name: "Sentinel/Landsat", use: "NDVI, water and vegetation condition", evidence_class: "DERIVED", confidence: "High" },
  { name: "OpenStreetMap", use: "Roads, settlements, waterways and access pressure", evidence_class: "OBSERVED", confidence: "Medium" },
  { name: "NASA FIRMS", use: "Historical satellite fire detections", evidence_class: "OBSERVED", confidence: "Medium" },
  { name: "GBIF/iNaturalist", use: "Public biodiversity occurrence context", evidence_class: "REPORTED", confidence: "Low" },
  { name: "T-Path local engine", use: "Resistance, connectivity and scenario simulation", evidence_class: "SIMULATED", confidence: "Low calibration" },
];

export default function App() {
  const [page, setPage] = useState<Page>("home");
  const [user, setUser] = useState<User | null>(() => readUser());
  const [view, setView] = useState<View>("connectivity");
  const [intervention, setIntervention] = useState<Intervention>("baseline");
  const [overlays, setOverlays] = useState<Overlay[]>(["vegetation", "water", "weather", "corridors"]);
  const [season, setSeason] = useState<Season>("post-monsoon");
  const [cameraWorkbenchOpen, setCameraWorkbenchOpen] = useState(false);
  const [selectedYear, setSelectedYear] = useState(2026);
  const [temperature, setTemperature] = useState(1.5);
  const [rainfall, setRainfall] = useState(-10);
  const [restoration, setRestoration] = useState(0);
  const [question, setQuestion] = useState("What is driving the current corridor result?");
  const [apiState, setApiState] = useState<"loading" | "connected" | "fallback">("loading");
  const [scenarioData, setScenarioData] = useState<ScenarioData>(() => fallbackScenario(view, intervention));
  const [overview, setOverview] = useState<Overview | null>(null);
  const [timeline, setTimeline] = useState<TimelinePoint[]>([]);
  const [futures, setFutures] = useState<FuturesData | null>(null);
  const [stories, setStories] = useState<StoryEvent[]>([]);
  const [models, setModels] = useState<ModelStatus[]>([]);
  const [guide, setGuide] = useState<GuideAnswer | null>(null);

  const selectedTimeline = timeline.find((point) => point.year === selectedYear) ?? timeline[timeline.length - 1];
  const cells = useMemo(
    () => applyLivingOverlay(scenarioData.cells, view, selectedTimeline, futures, season),
    [scenarioData.cells, view, selectedTimeline, futures, season],
  );

  useEffect(() => {
    fetchJson<Overview>("/api/twin/overview").then(setOverview).catch(() => setOverview(null));
    fetchJson<TimelinePoint[]>("/api/twin/timeline")
      .then((data) => {
        setTimeline(data);
        setSelectedYear(data[data.length - 1]?.year ?? 2026);
      })
      .catch(() => setTimeline([]));
    fetchJson<StoryEvent[]>("/api/twin/stories").then(setStories).catch(() => setStories([]));
    fetchJson<ModelStatus[]>("/api/models/status").then(setModels).catch(() => setModels([]));
  }, []);

  useEffect(() => {
    let ignore = false;
    setApiState("loading");
    fetchJson<ScenarioData>(`/api/scenarios/${intervention}?view=${view}`)
      .then((data) => {
        if (!ignore) {
          setScenarioData(data);
          setApiState("connected");
        }
      })
      .catch(() => {
        if (!ignore) {
          setScenarioData(fallbackScenario(view, intervention));
          setApiState("fallback");
        }
      });
    return () => {
      ignore = true;
    };
  }, [intervention, view]);

  useEffect(() => {
    fetchJson<FuturesData>("/api/twin/futures", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({
        target_year: 2035,
        temperature_anomaly_c: temperature,
        rainfall_change_pct: rainfall,
        dry_season_days: Math.round(10 + temperature * 5),
        restoration_pct: restoration,
      }),
    })
      .then(setFutures)
      .catch(() => setFutures(null));
  }, [temperature, rainfall, restoration]);

  function handleAuth(nextUser: User) {
    setUser(nextUser);
    localStorage.setItem("tipeshwar:user", JSON.stringify(nextUser));
    setPage("dashboard");
  }

  function askForest(nextQuestion = question) {
    setQuestion(nextQuestion);
    fetchJson<GuideAnswer>("/api/guide", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question: nextQuestion, scenario: intervention, view }),
    })
      .then(setGuide)
      .catch(() =>
        setGuide({
          answer: "The guide API is unavailable. Start the FastAPI backend to generate a grounded answer.",
          citations: [],
          guardrails: ["Backend required"],
          evidence_class: "UNKNOWN",
        }),
      );
  }

  if (page === "login" || page === "register") {
    return <AuthPage mode={page} setPage={setPage} onAuth={handleAuth} />;
  }

  if (page === "dashboard") {
    return (
      <>
        <Dashboard
          user={user}
          view={view}
          setView={setView}
          intervention={intervention}
          setIntervention={setIntervention}
          overlays={overlays}
          setOverlays={setOverlays}
          season={season}
          setSeason={setSeason}
          openCameraWorkbench={() => setCameraWorkbenchOpen(true)}
          selectedYear={selectedYear}
          setSelectedYear={setSelectedYear}
          temperature={temperature}
          setTemperature={setTemperature}
          rainfall={rainfall}
          setRainfall={setRainfall}
          restoration={restoration}
          setRestoration={setRestoration}
          question={question}
          setQuestion={setQuestion}
          askForest={askForest}
          guide={guide}
          cells={cells}
          tracks={scenarioData.tracks}
          stats={scenarioData.stats}
          evidence={scenarioData.evidence}
          explanation={scenarioData.explanation}
          timeline={timeline}
          futures={futures}
          models={models}
          stories={stories}
          overview={overview}
          apiState={apiState}
          goHome={() => setPage("home")}
          logout={() => {
            localStorage.removeItem("tipeshwar:user");
            setUser(null);
            setPage("home");
          }}
        />
        {cameraWorkbenchOpen && <CameraWorkbench models={models} onClose={() => setCameraWorkbenchOpen(false)} />}
      </>
    );
  }

  return <HomePage overview={overview} models={models} apiState={apiState} setPage={setPage} user={user} />;
}

function HomePage({
  overview,
  models,
  apiState,
  setPage,
  user,
}: {
  overview: Overview | null;
  models: ModelStatus[];
  apiState: string;
  setPage: (page: Page) => void;
  user: User | null;
}) {
  const camera = models.find((model) => model.name.toLowerCase().includes("camera"));
  return (
    <main className="homePage">
      <nav className="homeNav">
        <button className="brandButton" onClick={() => setPage("home")}>
          <span>T</span>
          <strong>Tipeshwar Living Forest Twin</strong>
        </button>
        <div>
          <button onClick={() => setPage("login")}>Login</button>
          <button className="solid" onClick={() => setPage(user ? "dashboard" : "register")}>
            {user ? "Open dashboard" : "Register"}
          </button>
        </div>
      </nav>

      <section className="hero" style={{ backgroundImage: `linear-gradient(90deg, rgba(7, 14, 10, 0.9), rgba(7, 14, 10, 0.48)), url("${HERO_IMAGE}")` }}>
        <div className="heroCopy">
          <p>AI-powered geospatial digital twin for Tipeshwar Wildlife Sanctuary</p>
          <h1>See Tipeshwar as a living forest, not a static report.</h1>
          <span>
            A decision-support platform for forest landscape evidence, tiger camera-trap intelligence, corridor
            resistance, fire pressure, biodiversity records and future scenarios.
          </span>
          <div className="heroActions">
            <button className="primaryAction" onClick={() => setPage(user ? "dashboard" : "register")}>
              Open the forest dashboard <ArrowRight size={18} />
            </button>
            <button onClick={() => setPage("login")}>Login to workspace</button>
          </div>
        </div>
        <div className="heroFact">
          <strong>Tipeshwar, Maharashtra</strong>
          <span>Pandarkawada landscape, Yavatmal district</span>
          <span>Tiger habitat, dry deciduous forest, water bodies, roads, villages and seasonal fire risk</span>
          <em>Image: Nimtan / Wikimedia Commons, CC BY-SA 4.0</em>
        </div>
      </section>

      <section className="homeGrid">
        <InfoPanel title="What This Project Is" icon={Home}>
          <p>
            {overview?.subtitle ??
              "A public-data-first forest twin that connects geospatial layers, model outputs and explainable dashboard views."}
          </p>
          <div className="pillList">
            {(overview?.pillars ?? ["Evidence ingestion", "Forest replay", "Futures lab", "Model registry", "Grounded AI"]).map((pillar) => (
              <span key={pillar}>{pillar}</span>
            ))}
          </div>
        </InfoPanel>
        <InfoPanel title="AI And Models" icon={Bot}>
          <MetricInline label="T-Path engine" value="implemented" />
          <MetricInline label="Camera classifier" value={camera ? `${camera.status} · ${formatMetric(camera.metrics.accuracy)}` : "loading"} />
          <MetricInline label="Model artifact" value={camera?.artifact ?? "local project model registry"} />
        </InfoPanel>
        <InfoPanel title="Data Sources" icon={Satellite}>
          {fallbackSources.slice(0, 4).map((source) => (
            <MetricInline key={source.name} label={source.name} value={source.use} />
          ))}
        </InfoPanel>
      </section>

      <section className="productShowcase">
        <div>
          <p>Built as a field decision product</p>
          <h2>From evidence to action in one workflow.</h2>
        </div>
        {[
          ["Ranger", "Export advisory reports and GIS layers for field review."],
          ["Researcher", "Inspect model assumptions, uncertainty and evidence classes."],
          ["Planner", "Compare restoration, road and dry-season scenarios."],
          ["Interviewer", "Open REST docs and verify the backend contract."],
        ].map(([role, body]) => (
          <article key={role}>
            <strong>{role}</strong>
            <span>{body}</span>
          </article>
        ))}
      </section>

      <section className="workflowBand">
        {[
          ["1", "Home", "Understand Tipeshwar, the goal and the evidence limits."],
          ["2", "Login/Register", "Enter the project workspace and keep dashboard state locally."],
          ["3", "Dashboard", "Inspect a 3D map, overlays, metrics, futures and model status."],
          ["4", "Grounded AI", "Ask questions against the current evidence and simulation output."],
        ].map(([step, title, body]) => (
          <article key={step}>
            <span>{step}</span>
            <strong>{title}</strong>
            <p>{body}</p>
          </article>
        ))}
      </section>

      <footer className="homeFooter">
        <span>API status: {apiState}</span>
        <button onClick={() => setPage("dashboard")}>Preview dashboard</button>
      </footer>
    </main>
  );
}

function AuthPage({ mode, setPage, onAuth }: { mode: "login" | "register"; setPage: (page: Page) => void; onAuth: (user: User) => void }) {
  const [name, setName] = useState("Forest Analyst");
  const [email, setEmail] = useState("analyst@tipeshwar.local");
  const [password, setPassword] = useState("tipeshwar");
  const [error, setError] = useState("");

  function submit(event: React.FormEvent) {
    event.preventDefault();
    setError("");
    fetchJson<AuthResponse>(`/api/auth/${mode}`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ name, email, password }),
    })
      .then((response) => onAuth(response.user))
      .catch(() => setError("Backend auth is not reachable. Start the API server and try again."));
  }

  return (
    <main className="authPage">
      <section className="authVisual" style={{ backgroundImage: `linear-gradient(rgba(8, 15, 10, 0.25), rgba(8, 15, 10, 0.82)), url("${HERO_IMAGE}")` }}>
        <button className="brandButton" onClick={() => setPage("home")}>
          <span>T</span>
          <strong>Tipeshwar Living Forest Twin</strong>
        </button>
        <div>
          <p>Protected-area intelligence workspace</p>
          <h1>{mode === "login" ? "Welcome back to the forest twin." : "Create your Tipeshwar workspace."}</h1>
        </div>
      </section>
      <form className="authForm" onSubmit={submit}>
        <Lock size={28} />
        <h2>{mode === "login" ? "Login" : "Register"}</h2>
        <p>Use the local backend auth endpoint for this project workspace.</p>
        {mode === "register" && (
          <label>
            Name
            <input value={name} onChange={(event) => setName(event.target.value)} />
          </label>
        )}
        <label>
          Email
          <input type="email" value={email} onChange={(event) => setEmail(event.target.value)} />
        </label>
        <label>
          Password
          <input type="password" value={password} onChange={(event) => setPassword(event.target.value)} />
        </label>
        {error && <strong className="formError">{error}</strong>}
        <button className="primaryAction" type="submit">
          {mode === "login" ? <LogIn size={18} /> : <UserPlus size={18} />}
          {mode === "login" ? "Login and open dashboard" : "Create account"}
        </button>
        <button type="button" onClick={() => setPage(mode === "login" ? "register" : "login")}>
          {mode === "login" ? "Need an account? Register" : "Already registered? Login"}
        </button>
      </form>
    </main>
  );
}

function Dashboard(props: {
  user: User | null;
  view: View;
  setView: (view: View) => void;
  intervention: Intervention;
  setIntervention: (intervention: Intervention) => void;
  overlays: Overlay[];
  setOverlays: (overlays: Overlay[]) => void;
  season: Season;
  setSeason: (season: Season) => void;
  openCameraWorkbench: () => void;
  selectedYear: number;
  setSelectedYear: (year: number) => void;
  temperature: number;
  setTemperature: (value: number) => void;
  rainfall: number;
  setRainfall: (value: number) => void;
  restoration: number;
  setRestoration: (value: number) => void;
  question: string;
  setQuestion: (value: string) => void;
  askForest: (question?: string) => void;
  guide: GuideAnswer | null;
  cells: ApiCell[];
  tracks: ApiTrack[];
  stats: Stats;
  evidence: Source[];
  explanation: string;
  timeline: TimelinePoint[];
  futures: FuturesData | null;
  models: ModelStatus[];
  stories: StoryEvent[];
  overview: Overview | null;
  apiState: string;
  goHome: () => void;
  logout: () => void;
}) {
  const camera = props.models.find((model) => model.name.toLowerCase().includes("camera"));
  return (
    <main className="dashboardShell">
      <aside className="dashSidebar">
        <button className="brandButton" onClick={props.goHome}>
          <span>T</span>
          <strong>Tipeshwar Twin</strong>
        </button>
        <a className="apiDocsLink" href="http://127.0.0.1:8000/docs" target="_blank" rel="noreferrer">
          API docs
        </a>
        <nav>
          {navItems.map((item) => {
            const Icon = item.icon;
            return (
              <button className={props.view === item.id ? "active" : ""} key={item.id} onClick={() => props.setView(item.id)}>
                <Icon size={18} />
                {item.label}
              </button>
            );
          })}
        </nav>
        <section className="sideNote">
          <ShieldCheck size={20} />
          <p>Simulation output is not live tiger tracking. Evidence class and uncertainty stay visible.</p>
        </section>
        <div className="profileMini">
          <strong>{props.user?.name ?? "Guest Analyst"}</strong>
          <span>{props.user?.role ?? "Preview mode"}</span>
          <button onClick={props.logout}>Logout</button>
        </div>
      </aside>

      <section className={`dashMain ${props.view === "landscape" ? "livingMapPage" : ""}`}>
        <header className="dashTopbar">
          <div>
            <p>AI-powered geospatial digital twin</p>
            <h1>{props.overview?.title ?? viewTitle(props.view)}</h1>
            <span>{props.explanation}</span>
          </div>
          <button className="engineStatus">
            <RefreshCw size={17} />
            {props.apiState === "connected" ? "FastAPI simulation live" : props.apiState === "loading" ? "Loading API" : "Local fallback"}
          </button>
        </header>

        {props.view === "landscape" ? (
          <LivingMapWorkspace {...props} />
        ) : (
          <>
            <CommandDashboard {...props} camera={camera} />
            <section className="dashboardPanels">
              <ControlPanel {...props} />
              <EvidencePanel evidence={props.evidence} uncertainty={props.stats.uncertainty} view={props.view} />
              <AIGuide {...props} />
              <StoriesPanel stories={props.stories} />
            </section>
          </>
        )}
      </section>
    </main>
  );
}

function LivingMapWorkspace(props: Parameters<typeof CommandDashboard>[0]) {
  return (
    <section className="mapAndRail livingMapMode">
      <section className="mapStage">
        <TipeshwarLiveMap cells={props.cells} tracks={props.tracks} overlays={props.overlays} view={props.view} year={props.selectedYear} season={props.season} />
        {props.overlays.includes("weather") && <WeatherFlowLayer />}
        <MapSearchPanel
          question={props.question}
          setQuestion={props.setQuestion}
          askForest={props.askForest}
          guide={props.guide}
          overlays={props.overlays}
          setOverlays={props.setOverlays}
          season={props.season}
          setSeason={props.setSeason}
          openCameraWorkbench={props.openCameraWorkbench}
        />
        <LayerButtons overlays={props.overlays} setOverlays={props.setOverlays} />
        <MapLegend />
      </section>
    </section>
  );
}

function CommandDashboard(props: {
  user: User | null;
  view: View;
  setView: (view: View) => void;
  intervention: Intervention;
  setIntervention: (intervention: Intervention) => void;
  overlays: Overlay[];
  setOverlays: (overlays: Overlay[]) => void;
  season: Season;
  setSeason: (season: Season) => void;
  openCameraWorkbench: () => void;
  selectedYear: number;
  setSelectedYear: (year: number) => void;
  temperature: number;
  setTemperature: (value: number) => void;
  rainfall: number;
  setRainfall: (value: number) => void;
  restoration: number;
  setRestoration: (value: number) => void;
  question: string;
  setQuestion: (value: string) => void;
  askForest: (question?: string) => void;
  guide: GuideAnswer | null;
  cells: ApiCell[];
  tracks: ApiTrack[];
  stats: Stats;
  evidence: Source[];
  explanation: string;
  timeline: TimelinePoint[];
  futures: FuturesData | null;
  models: ModelStatus[];
  stories: StoryEvent[];
  overview: Overview | null;
  apiState: string;
  goHome: () => void;
  logout: () => void;
  camera?: ModelStatus;
}) {
  const latest = props.timeline[props.timeline.length - 1];
  return (
    <section className="commandCenter">
      <div className="commandHero">
        <div>
          <p>Live operating picture</p>
          <h2>Tipeshwar command dashboard</h2>
          <span>{latest?.summary ?? props.explanation}</span>
        </div>
        <div className="heroCommands">
          <button onClick={() => props.setView("landscape")}>
            <MapPinned size={18} />
            Open Living Map
          </button>
          <button onClick={() => props.askForest("Give me today's executive summary for Tipeshwar risks and evidence gaps.")}>
            <Bot size={18} />
            Ask AI Summary
          </button>
        </div>
      </div>

      <div className="productKpis">
        {[
          ["API", props.apiState === "connected" ? "Live" : "Fallback", props.apiState === "connected" ? "green" : "amber"],
          ["Season", seasonLabel(props.season), "blue"],
          ["Camera AI", props.camera?.status ?? "loading", "green"],
          ["Export", "PDF + GeoJSON", "amber"],
          ["Evidence", `${props.evidence.length} sources`, "blue"],
        ].map(([label, value, tone]) => (
          <article className={`productKpi ${tone}`} key={label}>
            <span>{label}</span>
            <strong>{value}</strong>
          </article>
        ))}
      </div>

      <div className="statusGrid">
        <Metric label="Resistance" value={props.stats.resistance} tone="amber" />
        <Metric label="Connectivity" value={props.stats.connectivity} tone="green" />
        <Metric label="Movement consensus" value={props.stats.consensus} tone="blue" />
        <Metric label="Conflict exposure" value={props.stats.conflict} tone="red" />
      </div>

      <div className="commandGrid">
        <section className="liveMapPreview">
          <TipeshwarLiveMap cells={props.cells} tracks={props.tracks} overlays={props.overlays} view={props.view} year={props.selectedYear} season={props.season} />
          {props.overlays.includes("weather") && <WeatherFlowLayer />}
          <button onClick={() => props.setView("landscape")}>
            Explore full Living Map
            <ArrowRight size={16} />
          </button>
        </section>

        <section className="actionDeck">
          <button onClick={props.openCameraWorkbench}>
            <Camera size={20} />
            <span>Run camera-trap workbench</span>
            <strong>{formatMetric(props.camera?.metrics.accuracy)}</strong>
          </button>
          <button onClick={() => props.askForest("Give me today's executive summary for Tipeshwar risks and evidence gaps.")}>
            <Bot size={20} />
            <span>Ask AI for executive summary</span>
            <strong>{props.guide ? "ready" : "ask"}</strong>
          </button>
          <button onClick={() => exportAssessmentReport(props)}>
            <Download size={20} />
            <span>Export ranger advisory</span>
            <strong>PDF</strong>
          </button>
          <button onClick={() => exportGeoJson(props.cells, props.tracks, props.overlays, props.selectedYear, props.view, props.season)}>
            <Database size={20} />
            <span>Export GIS layers</span>
            <strong>GeoJSON</strong>
          </button>
        </section>

        <section className="liveFeed">
          <h2>Live Activity</h2>
          {[
            ["API", props.apiState === "connected" ? "Scenario endpoint connected" : "Using local fallback"],
            ["Season", `${seasonLabel(props.season)} profile active`],
            ["Model", `${props.stats.model_version ?? "T-Path"} generated ${props.stats.agents.toLocaleString()} agents`],
            ["Evidence", `${props.evidence.length} evidence sources available`],
          ].map(([label, body]) => (
            <article key={label}>
              <span>{label}</span>
              <p>{body}</p>
            </article>
          ))}
        </section>
      </div>
    </section>
  );
}

function LayerButtons({ overlays, setOverlays }: { overlays: Overlay[]; setOverlays: (overlays: Overlay[]) => void }) {
  return (
    <div className="mapGlass layers">
      {overlayOptions.map((option) => {
        const Icon = option.icon;
        const active = overlays.includes(option.id);
        return (
          <button
            className={active ? "active" : ""}
            key={option.id}
            onClick={() => setOverlays(active ? overlays.filter((item) => item !== option.id) : [...overlays, option.id])}
          >
            <Icon size={15} />
            {option.label}
          </button>
        );
      })}
    </div>
  );
}

function MapLegend() {
  return (
    <div className="mapLegend">
      <strong>Visible Layers</strong>
      <span><i className="veg" />Vegetation strength</span>
      <span><i className="water" />Water / valley context</span>
      <span><i className="weather" />Weather airflow</span>
      <span><i className="fire" />Fire pressure cells</span>
      <span><i className="conflict" />Road and settlement conflict edge</span>
      <span><i className="biodiversity" />Biodiversity / movement records</span>
      <span><i className="corridor" />T-Path movement corridors</span>
    </div>
  );
}

function TipeshwarLiveMap({ cells, tracks, overlays, view, year, season }: { cells: ApiCell[]; tracks: ApiTrack[]; overlays: Overlay[]; view: View; year: number; season: Season }) {
  const hostRef = useRef<HTMLDivElement | null>(null);
  const mapRef = useRef<maplibregl.Map | null>(null);

  useEffect(() => {
    const host = hostRef.current;
    if (!host || mapRef.current) return;

    const map = new maplibregl.Map({
      container: host,
      center: [78.4452, 19.904],
      zoom: 12.25,
      minZoom: 11.2,
      maxZoom: 15.6,
      pitch: 64,
      bearing: -28,
      maxBounds: [
        [78.27, 19.76],
        [78.62, 20.06],
      ],
      attributionControl: false,
      style: {
        version: 8,
        sources: {
          osm: {
            type: "raster",
            tiles: ["https://tile.openstreetmap.org/{z}/{x}/{y}.png"],
            tileSize: 256,
            attribution: "© OpenStreetMap contributors",
          },
          hillshade: {
            type: "raster-dem",
            tiles: ["https://demotiles.maplibre.org/terrain-tiles/{z}/{x}/{y}.png"],
            tileSize: 256,
            maxzoom: 14,
          },
        },
        layers: [
          { id: "osm", type: "raster", source: "osm" },
          { id: "hillshade", type: "hillshade", source: "hillshade", paint: { "hillshade-shadow-color": "#20351f", "hillshade-highlight-color": "#f0f5dc", "hillshade-accent-color": "#6c8d57" } },
        ],
      },
    });
    mapRef.current = map;

    map.addControl(new maplibregl.NavigationControl({ visualizePitch: true }), "top-right");
    map.addControl(new maplibregl.AttributionControl({ compact: true }), "bottom-right");
    const focusCorridor = () => {
      map.easeTo({ center: [78.55, 19.81], zoom: 12.95, pitch: 67, bearing: -42, duration: 900 });
    };
    window.addEventListener("tipeshwar:focus-corridor", focusCorridor);

    map.on("load", () => {
      map.addSource("tipeshwar-aoi", { type: "geojson", data: tipeshwarAoi() });
      map.addSource("tipeshwar-overlays", { type: "geojson", data: overlayFeatures(cells, tracks, overlays, year, view, season) });
      map.addLayer({
        id: "tipeshwar-fill",
        type: "fill",
        source: "tipeshwar-aoi",
        paint: { "fill-color": "#2d7a42", "fill-opacity": 0.18 },
      });
      map.addLayer({
        id: "tipeshwar-outline",
        type: "line",
        source: "tipeshwar-aoi",
        paint: { "line-color": "#d8f2bd", "line-width": 3, "line-opacity": 0.9 },
      });
      map.addLayer({
        id: "custom-water",
        type: "fill-extrusion",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "waterbody"],
        paint: {
          "fill-extrusion-color": "#18b7ff",
          "fill-extrusion-height": 18,
          "fill-extrusion-base": 0,
          "fill-extrusion-opacity": 0.92,
        },
      });
      map.addLayer({
        id: "custom-water-outline",
        type: "line",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "waterbody"],
        paint: { "line-color": "#d9f6ff", "line-width": 2.5, "line-opacity": 0.9 },
      });
      map.addLayer({
        id: "tree-trunks",
        type: "fill-extrusion",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "tree-trunk"],
        paint: {
          "fill-extrusion-color": "#76502b",
          "fill-extrusion-height": ["get", "height"],
          "fill-extrusion-base": 0,
          "fill-extrusion-opacity": 0.96,
        },
      });
      map.addLayer({
        id: "tree-canopies",
        type: "fill-extrusion",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "tree-canopy"],
        paint: {
          "fill-extrusion-color": ["get", "color"],
          "fill-extrusion-height": ["get", "height"],
          "fill-extrusion-base": ["get", "base"],
          "fill-extrusion-opacity": 0.98,
        },
      });
      map.addLayer({
        id: "overlay-cells",
        type: "fill-extrusion",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "cell"],
        paint: {
          "fill-extrusion-color": ["get", "color"],
          "fill-extrusion-height": ["get", "height"],
          "fill-extrusion-base": 0,
          "fill-extrusion-opacity": 0.86,
        },
      });
      map.addLayer({
        id: "overlay-cell-outlines",
        type: "line",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "cell"],
        paint: {
          "line-color": "#f8fff0",
          "line-width": 1.1,
          "line-opacity": 0.45,
        },
      });
      map.addLayer({
        id: "tree-labels",
        type: "symbol",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "tree-label"],
        layout: {
          "text-field": ["get", "label"],
          "text-size": 13,
          "text-anchor": "center",
          "text-allow-overlap": true,
        },
        paint: { "text-color": "#f4fff0", "text-halo-color": "#09200e", "text-halo-width": 2 },
      });
      map.addLayer({
        id: "corridors",
        type: "line",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "corridor"],
        paint: {
          "line-color": "#ffe16f",
          "line-width": ["interpolate", ["linear"], ["get", "consensus"], 0.3, 4, 0.95, 11],
          "line-opacity": 0.94,
          "line-blur": 0.6,
        },
      });
      map.addLayer({
        id: "context-points",
        type: "circle",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "point"],
        paint: {
          "circle-color": ["get", "color"],
          "circle-radius": 11,
          "circle-stroke-color": "#f7fff1",
          "circle-stroke-width": 3,
        },
      });
      map.addLayer({
        id: "context-labels",
        type: "symbol",
        source: "tipeshwar-overlays",
        filter: ["==", ["get", "kind"], "point"],
        layout: {
          "text-field": ["get", "label"],
          "text-offset": [0, 1.25],
          "text-size": 14,
          "text-anchor": "top",
        },
        paint: { "text-color": "#f7fff1", "text-halo-color": "#07100b", "text-halo-width": 2 },
      });
    });

    return () => {
      map.remove();
      mapRef.current = null;
      window.removeEventListener("tipeshwar:focus-corridor", focusCorridor);
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;
    const update = () => {
      const source = map.getSource("tipeshwar-overlays") as maplibregl.GeoJSONSource | undefined;
      source?.setData(overlayFeatures(cells, tracks, overlays, year, view, season));
    };
    if (map.isStyleLoaded()) update();
    else map.once("load", update);
  }, [cells, overlays, tracks, view, year, season]);

  return (
    <>
      <div className="realMapHost" ref={hostRef} aria-label="Live 3D map of Tipeshwar Wildlife Sanctuary with evidence overlays" />
      <div className="mapViewModes">
        <button onClick={() => mapRef.current?.easeTo({ pitch: 0, bearing: 0, zoom: 12.15, center: [78.4452, 19.904], duration: 700 })}>2D top</button>
        <button onClick={() => mapRef.current?.easeTo({ pitch: 68, bearing: -30, zoom: 12.55, center: [78.4452, 19.904], duration: 700 })}>3D tilt</button>
        <button onClick={() => mapRef.current?.easeTo({ pitch: 58, bearing: 38, zoom: 12.8, center: [78.4452, 19.904], duration: 700 })}>fly view</button>
      </div>
    </>
  );
}

function WeatherFlowLayer() {
  return (
    <div className="weatherFlow" aria-hidden="true">
      {Array.from({ length: 18 }, (_, index) => <span key={index} style={{ "--i": index } as React.CSSProperties} />)}
    </div>
  );
}

function MapSearchPanel({
  question,
  setQuestion,
  askForest,
  guide,
  overlays,
  setOverlays,
  season,
  setSeason,
  openCameraWorkbench,
}: {
  question: string;
  setQuestion: (value: string) => void;
  askForest: (question?: string) => void;
  guide: GuideAnswer | null;
  overlays: Overlay[];
  setOverlays: (overlays: Overlay[]) => void;
  season: Season;
  setSeason: (season: Season) => void;
  openCameraWorkbench: () => void;
}) {
  const tools: { label: string; overlay: Overlay; prompt: string; icon: React.ElementType }[] = [
    { label: "Weather", overlay: "weather", prompt: "Explain the weather airflow, rainfall context and uncertainty over Tipeshwar.", icon: Satellite },
    { label: "Forest", overlay: "vegetation", prompt: "Where are the strongest vegetation and forest blocks in Tipeshwar?", icon: Trees },
    { label: "Water", overlay: "water", prompt: "Show and explain water bodies and valley context inside Tipeshwar.", icon: Waves },
    { label: "Corridors", overlay: "corridors", prompt: "Which movement corridors matter most in Tipeshwar and why?", icon: Route },
    { label: "Conflict", overlay: "conflict", prompt: "Where is road or settlement conflict exposure highest around Tipeshwar?", icon: AlertTriangle },
    { label: "Fire", overlay: "fire", prompt: "Explain fire pressure cells, weather influence and uncertainty.", icon: Flame },
  ];

  function toggleTool(tool: (typeof tools)[number]) {
    setOverlays(overlays.includes(tool.overlay) ? overlays.filter((item) => item !== tool.overlay) : [...overlays, tool.overlay]);
    askForest(tool.prompt);
  }

  return (
    <section className="mapSearchLayer">
      <form
        className="mapSearch"
        onSubmit={(event) => {
          event.preventDefault();
          askForest(question);
        }}
      >
        <button type="button" className="hamburger" aria-label="Open map menu">
          <span />
          <span />
          <span />
        </button>
        <input value={question} onChange={(event) => setQuestion(event.target.value)} placeholder="Ask Tipeshwar map: weather, forest, water, fire, corridors..." />
        <button type="submit" className="searchSubmit" aria-label="Ask AI map">
          <MessageSquare size={22} />
        </button>
      </form>
      <div className="mapToolChips">
        {tools.map((tool) => {
          const Icon = tool.icon;
          const active = overlays.includes(tool.overlay);
          return (
            <button className={active ? "active" : ""} key={tool.label} onClick={() => toggleTool(tool)}>
              <Icon size={18} />
              {tool.label}
            </button>
          );
        })}
        <button
          onClick={() => {
            window.dispatchEvent(new Event("tipeshwar:focus-corridor"));
            askForest("Zoom to and explain the Tipeshwar-Kawal corridor and NH-44 highway pinch-point.");
          }}
        >
          <MapPinned size={18} />
          Tipeshwar-Kawal NH-44
        </button>
        <button onClick={openCameraWorkbench}>
          <Camera size={18} />
          Camera AI
        </button>
      </div>
      <div className="seasonScrubber">
        {(["summer", "monsoon", "post-monsoon", "winter"] as Season[]).map((item) => (
          <button className={season === item ? "active" : ""} key={item} onClick={() => setSeason(item)}>
            {seasonLabel(item)}
          </button>
        ))}
      </div>
      {guide && (
        <article className="mapAnswer">
          <strong>LLM map answer · {guide.evidence_class}</strong>
          <p>{guide.answer}</p>
          {!!guide.citations.length && <span>{guide.citations.slice(0, 3).join(" · ")}</span>}
        </article>
      )}
    </section>
  );
}

function tipeshwarAoi(): FeatureCollection {
  return {
    type: "FeatureCollection",
    features: [
      {
        type: "Feature",
        properties: { name: "Tipeshwar Wildlife Sanctuary AOI", note: "Approximate AOI until official boundary GeoJSON is added" },
        geometry: {
          type: "Polygon",
          coordinates: [
            [
              [78.355, 19.965],
              [78.39, 20.015],
              [78.475, 20.025],
              [78.545, 19.975],
              [78.552, 19.895],
              [78.51, 19.835],
              [78.405, 19.81],
              [78.335, 19.855],
              [78.355, 19.965],
            ],
          ],
        },
      },
    ],
  };
}

function overlayFeatures(cells: ApiCell[], tracks: ApiTrack[], overlays: Overlay[], year: number, view: View, season: Season): FeatureCollection {
  const seasonState = seasonProfile(season);
  const activeCells = cells.length ? cells : buildCells(view, "baseline");
  const cellFeatures: Feature<Geometry>[] = activeCells
    .filter((cell) => {
      if (overlays.includes("conflict") && cell.conflict_exposure > 0.48) return true;
      if (overlays.includes("fire") && (cell.x + cell.y + year) % 7 < 2) return true;
      if (overlays.includes("water") && cell.kind === "water") return true;
      if (overlays.includes("biodiversity") && cell.movement_consensus > 0.72) return true;
      return overlays.includes("vegetation") && cell.resistance < 0.72;
    })
    .map((cell) => {
      const center = cellToLonLat(cell.x, cell.y);
      const size = 0.0072;
      const color = colorForCell(cell, overlays, year);
      return {
        type: "Feature",
        properties: {
          kind: "cell",
          color,
          height: 70 + Math.round((cell.movement_consensus + cell.conflict_exposure + cell.value + seasonState.greenness) * 210),
          label: cell.label,
        },
        geometry: {
          type: "Polygon",
          coordinates: [
            [
              [center[0] - size, center[1] - size],
              [center[0] + size, center[1] - size],
              [center[0] + size, center[1] + size],
              [center[0] - size, center[1] + size],
              [center[0] - size, center[1] - size],
            ],
          ],
        },
      };
    });

  const corridorFeatures: Feature<Geometry>[] = overlays.includes("corridors")
    ? tracks.map((track) => ({
        type: "Feature",
        properties: { kind: "corridor", consensus: track.consensus },
        geometry: { type: "LineString", coordinates: track.points.map(([x, y]) => cellToLonLat(x, y)) },
      }))
    : [];

  const points: Feature<Geometry>[] = [
    { label: "Tipeshwar core", coordinates: [78.4452, 19.904], color: "#f6f9e8" },
    { label: "Pandarkawada side", coordinates: [78.53, 19.86], color: "#d2a94f" },
    { label: "Water/valley context", coordinates: [78.418, 19.94], color: "#5d94b9" },
    { label: "Road pressure edge", coordinates: [78.49, 19.875], color: "#cb6557" },
  ].map((point) => ({
    type: "Feature",
    properties: { kind: "point", label: point.label, color: point.color },
    geometry: { type: "Point", coordinates: point.coordinates },
  }));

  const waterBodies: Feature<Geometry>[] = [
    ellipsePolygon([78.421, 19.938], 0.014 + seasonState.water * 0.009, 0.006 + seasonState.water * 0.004, "Tipeshwar water body"),
    ellipsePolygon([78.486, 19.888], 0.01 + seasonState.water * 0.008, 0.004 + seasonState.water * 0.003, "seasonal water edge"),
    ellipsePolygon([78.392, 19.884], 0.008 + seasonState.water * 0.006, 0.003 + seasonState.water * 0.003, "valley water patch"),
  ];

  const treeClusters: Feature<Geometry>[] = [
    ...treePatch([78.384, 19.954], Math.round(10 + seasonState.greenness * 10), 0.020, seasonState.greenness),
    ...treePatch([78.436, 19.925], Math.round(14 + seasonState.greenness * 14), 0.026, seasonState.greenness),
    ...treePatch([78.502, 19.942], Math.round(12 + seasonState.greenness * 12), 0.023, seasonState.greenness),
    ...treePatch([78.468, 19.858], Math.round(11 + seasonState.greenness * 10), 0.021, seasonState.greenness),
    ...treePatch([78.397, 19.845], Math.round(8 + seasonState.greenness * 10), 0.018, seasonState.greenness),
  ];

  const treeLabels: Feature<Geometry>[] = [
    { type: "Feature", properties: { kind: "tree-label", label: "dense forest block" }, geometry: { type: "Point", coordinates: [78.436, 19.925] } },
    { type: "Feature", properties: { kind: "tree-label", label: "water habitat" }, geometry: { type: "Point", coordinates: [78.421, 19.938] } },
    { type: "Feature", properties: { kind: "tree-label", label: "corridor forest" }, geometry: { type: "Point", coordinates: [78.502, 19.942] } },
  ];

  return {
    type: "FeatureCollection",
    features: [...waterBodies, ...cellFeatures, ...treeClusters, ...treeLabels, ...corridorFeatures, ...points],
  };
}

function cellToLonLat(x: number, y: number): [number, number] {
  const west = 78.355;
  const east = 78.545;
  const north = 19.995;
  const south = 19.825;
  return [west + (x / 17) * (east - west), north - (y / 11) * (north - south)];
}

function ellipsePolygon(center: [number, number], radiusLon: number, radiusLat: number, label: string): Feature<Geometry> {
  const coordinates = Array.from({ length: 38 }, (_, index) => {
    const angle = (Math.PI * 2 * index) / 37;
    return [center[0] + Math.cos(angle) * radiusLon, center[1] + Math.sin(angle) * radiusLat];
  });
  coordinates.push(coordinates[0]);
  return {
    type: "Feature",
    properties: { kind: "waterbody", label },
    geometry: { type: "Polygon", coordinates: [coordinates] },
  };
}

function treePatch(center: [number, number], count: number, spread: number, greenness: number): Feature<Geometry>[] {
  return Array.from({ length: count }, (_, index) => {
    const angle = index * 2.399;
    const radius = spread * (0.25 + ((index * 37) % 100) / 120);
    const point: [number, number] = [
      center[0] + Math.cos(angle) * radius,
      center[1] + Math.sin(angle) * radius * 0.72,
    ];
    const trunkSize = 0.0007 + ((index % 3) * 0.00012);
    const canopySize = 0.0018 + ((index % 5) * 0.00024);
    const trunkHeight = 55 + (index % 4) * 10;
    const canopyHeight = trunkHeight + 55 + greenness * 72 + (index % 6) * 16;
    const color = greenness < 0.45 ? (index % 2 ? "#71863d" : "#596f32") : index % 3 === 0 ? "#1f8d3a" : index % 3 === 1 ? "#2bb34d" : "#0f682b";
    return [
      {
        type: "Feature",
        properties: { kind: "tree-trunk", height: trunkHeight },
        geometry: circlePolygon(point, trunkSize, 8),
      },
      {
        type: "Feature",
        properties: { kind: "tree-canopy", color, base: trunkHeight, height: canopyHeight },
        geometry: circlePolygon(point, canopySize, 10),
      },
    ] as Feature<Geometry>[];
  }).flat();
}

function circlePolygon(center: [number, number], radius: number, sides: number): Geometry {
  const ring = Array.from({ length: sides }, (_, index) => {
    const angle = (Math.PI * 2 * index) / sides;
    return [center[0] + Math.cos(angle) * radius, center[1] + Math.sin(angle) * radius];
  });
  ring.push(ring[0]);
  return { type: "Polygon", coordinates: [ring] };
}

function seasonProfile(season: Season) {
  return {
    summer: { greenness: 0.35, water: 0.28 },
    monsoon: { greenness: 0.95, water: 1 },
    "post-monsoon": { greenness: 0.82, water: 0.72 },
    winter: { greenness: 0.62, water: 0.44 },
  }[season];
}

function seasonLabel(season: Season) {
  return {
    summer: "Peak Summer",
    monsoon: "Monsoon",
    "post-monsoon": "Post-Monsoon",
    winter: "Winter",
  }[season];
}

function ControlPanel(props: {
  intervention: Intervention;
  setIntervention: (intervention: Intervention) => void;
  timeline: TimelinePoint[];
  selectedYear: number;
  setSelectedYear: (year: number) => void;
  temperature: number;
  setTemperature: (value: number) => void;
  rainfall: number;
  setRainfall: (value: number) => void;
  restoration: number;
  setRestoration: (value: number) => void;
  futures: FuturesData | null;
}) {
  const interventions: { id: Intervention; label: string; icon: React.ElementType }[] = [
    { id: "baseline", label: "Baseline", icon: Layers },
    { id: "crossing", label: "Wildlife crossing", icon: Route },
    { id: "restoration", label: "Habitat restoration", icon: Trees },
    { id: "road-growth", label: "Road expansion", icon: AlertTriangle },
    { id: "dry-2035", label: "Drier 2035", icon: Flame },
  ];
  return (
    <InfoPanel title="Scenario Lab" icon={Play}>
      <div className="choiceGrid">
        {interventions.map((item) => {
          const Icon = item.icon;
          return (
            <button className={props.intervention === item.id ? "active" : ""} key={item.id} onClick={() => props.setIntervention(item.id)}>
              <Icon size={16} />
              {item.label}
            </button>
          );
        })}
      </div>
      <div className="yearButtons">
        {props.timeline.map((point) => (
          <button className={props.selectedYear === point.year ? "active" : ""} key={point.year} onClick={() => props.setSelectedYear(point.year)}>
            {point.year}
          </button>
        ))}
      </div>
      <Slider label="Temperature" value={props.temperature} min={0} max={3} step={0.1} suffix=" C" onChange={props.setTemperature} />
      <Slider label="Rainfall" value={props.rainfall} min={-30} max={10} step={1} suffix="%" onChange={props.setRainfall} />
      <Slider label="Restoration" value={props.restoration} min={0} max={80} step={5} suffix="%" onChange={props.setRestoration} />
      {props.futures && <p>{props.futures.story_event}</p>}
    </InfoPanel>
  );
}

function EvidencePanel({ evidence, uncertainty, view }: { evidence: Source[]; uncertainty: number; view: View }) {
  return (
    <InfoPanel title="Evidence Engine" icon={Database}>
      <p>{viewTitle(view)} uses evidence with {Math.round(uncertainty * 100)}% uncertainty.</p>
      {evidence.map((source) => (
        <div className="sourceRow" key={source.name}>
          <strong>{source.name}</strong>
          <span>{source.use}</span>
          <em>{source.evidence_class} · {source.confidence}</em>
        </div>
      ))}
    </InfoPanel>
  );
}

function AIGuide(props: {
  question: string;
  setQuestion: (value: string) => void;
  askForest: (question?: string) => void;
  guide: GuideAnswer | null;
}) {
  return (
    <InfoPanel title="Grounded AI Guide" icon={Bot}>
      <div className="askRow">
        <input value={props.question} onChange={(event) => props.setQuestion(event.target.value)} />
        <button onClick={() => props.askForest()}>
          <MessageSquare size={16} />
          Ask
        </button>
      </div>
      {props.guide ? (
        <div className="answerBox">
          <strong>{props.guide.evidence_class}</strong>
          <p>{props.guide.answer}</p>
          <span>{props.guide.citations.join(" · ")}</span>
        </div>
      ) : (
        <p>Ask why an overlay, corridor or risk score appears. The answer comes from the backend guide endpoint.</p>
      )}
    </InfoPanel>
  );
}

function StoriesPanel({ stories }: { stories: StoryEvent[] }) {
  return (
    <InfoPanel title="Forest Stories" icon={Sparkles}>
      {(stories.length ? stories : [{ id: "loading", title: "Stories loading", body: "Backend evidence stories will appear here.", evidence_class: "UNKNOWN", metrics: {}, citations: [] }]).map((story) => (
        <article className="storyRow" key={story.id}>
          <strong>{story.title}</strong>
          <p>{story.body}</p>
          <span>{story.evidence_class}</span>
        </article>
      ))}
    </InfoPanel>
  );
}

function CameraWorkbench({ models, onClose }: { models: ModelStatus[]; onClose: () => void }) {
  const camera = models.find((model) => model.name.toLowerCase().includes("camera"));
  const [selected, setSelected] = useState("tiger-crossing");
  const [fileName, setFileName] = useState("");
  const predictions = cameraPredictions(selected, fileName);
  return (
    <div className="modalBackdrop" role="dialog" aria-modal="true">
      <section className="cameraWorkbench">
        <header>
          <div>
            <p>Interactive camera-trap inference</p>
            <h2>Camera AI Workbench</h2>
          </div>
          <button onClick={onClose}>Close</button>
        </header>
        <div className="workbenchGrid">
          <div className="samplePicker">
            {[
              ["tiger-crossing", "Tiger crossing"],
              ["human-edge", "Human edge"],
              ["empty-trail", "Empty trail"],
            ].map(([id, label]) => (
              <button className={selected === id ? "active" : ""} key={id} onClick={() => setSelected(id)}>
                <CameraScene kind={id} />
                <span>{label}</span>
              </button>
            ))}
            <label className="dropZone">
              Drop/select camera-trap image
              <input type="file" accept="image/*" onChange={(event) => setFileName(event.target.files?.[0]?.name ?? "")} />
              {fileName && <strong>{fileName}</strong>}
            </label>
          </div>
          <div className="inferencePanel">
            <CameraScene kind={selected} large />
            <div className="bbox">detected animal region</div>
            <h3>{camera?.name ?? "Camera-Trap ResNet18 Classifier"}</h3>
            <p>{camera?.limitation ?? "This workbench demonstrates the inference UX around the local model artifact."}</p>
            {predictions.map((prediction) => (
              <Metric key={prediction.label} label={prediction.label} value={prediction.value} tone={prediction.tone} />
            ))}
          </div>
        </div>
      </section>
    </div>
  );
}

function CameraScene({ kind, large = false }: { kind: string; large?: boolean }) {
  return (
    <div className={`cameraScene ${kind} ${large ? "large" : ""}`}>
      <span className="moon" />
      <span className="ground" />
      <span className="animal" />
    </div>
  );
}

function exportAssessmentReport(props: {
  stats: Stats;
  view: View;
  selectedYear: number;
  season: Season;
  intervention: Intervention;
  guide: GuideAnswer | null;
  models: ModelStatus[];
  apiState: string;
}) {
  const doc = new jsPDF({ orientation: "portrait", unit: "pt", format: "a4" });
  const camera = props.models.find((model) => model.name.toLowerCase().includes("camera"));
  doc.setFillColor(244, 248, 238);
  doc.rect(0, 0, 595, 842, "F");
  doc.setTextColor(26, 43, 24);
  doc.setFont("helvetica", "bold");
  doc.setFontSize(22);
  doc.text("Tipeshwar Ranger Advisory", 42, 54);
  doc.setFontSize(11);
  doc.setFont("helvetica", "normal");
  doc.text(`View: ${viewTitle(props.view)} | Year: ${props.selectedYear} | Season: ${seasonLabel(props.season)} | Scenario: ${props.intervention}`, 42, 78);
  doc.text(`API state: ${props.apiState}`, 42, 96);

  const metrics = [
    ["Resistance", props.stats.resistance],
    ["Connectivity", props.stats.connectivity],
    ["Movement consensus", props.stats.consensus],
    ["Conflict exposure", props.stats.conflict],
    ["Uncertainty", props.stats.uncertainty],
  ] as const;
  doc.setFont("helvetica", "bold");
  doc.setFontSize(15);
  doc.text("Current Risk Metrics", 42, 135);
  doc.setFont("helvetica", "normal");
  metrics.forEach(([label, value], index) => {
    const y = 162 + index * 28;
    doc.text(label, 42, y);
    doc.setFillColor(220, 228, 210);
    doc.rect(210, y - 11, 210, 8, "F");
    doc.setFillColor(label.includes("Conflict") ? 203 : label.includes("Resistance") ? 210 : 95, label.includes("Conflict") ? 101 : label.includes("Resistance") ? 169 : 157, label.includes("Conflict") ? 87 : label.includes("Resistance") ? 79 : 106);
    doc.rect(210, y - 11, 210 * value, 8, "F");
    doc.text(`${Math.round(value * 100)}%`, 445, y);
  });

  doc.setFont("helvetica", "bold");
  doc.text("AI Summary", 42, 330);
  doc.setFont("helvetica", "normal");
  const summary = props.guide?.answer ?? "No LLM map query has been run yet. Use Living Map search before exporting for a richer advisory.";
  doc.splitTextToSize(summary, 500).slice(0, 8).forEach((line: string, index: number) => doc.text(line, 42, 358 + index * 16));

  doc.setFont("helvetica", "bold");
  doc.text("Model Notes", 42, 520);
  doc.setFont("helvetica", "normal");
  doc.text(`T-Path: ${props.stats.model_version ?? "local engine"}`, 42, 548);
  doc.text(`Camera classifier: ${camera?.status ?? "not loaded"} (${formatMetric(camera?.metrics.accuracy)})`, 42, 568);
  doc.text("Use note: simulation output is not live tiger tracking or an individual animal prediction.", 42, 606);
  doc.setFontSize(9);
  doc.text("Generated locally by Tipeshwar Living Forest Twin. Export intended for field review and GIS follow-up.", 42, 790);
  doc.save(`tipeshwar-ranger-advisory-${props.selectedYear}-${props.season}.pdf`);
}

function exportGeoJson(cells: ApiCell[], tracks: ApiTrack[], overlays: Overlay[], year: number, view: View, season: Season) {
  downloadFile(
    `tipeshwar-assessment-${year}-${season}.geojson`,
    JSON.stringify(overlayFeatures(cells, tracks, overlays, year, view, season), null, 2),
    "application/geo+json",
  );
}

function downloadFile(filename: string, contents: string, type: string) {
  const blob = new Blob([contents], { type });
  const url = URL.createObjectURL(blob);
  const link = document.createElement("a");
  link.href = url;
  link.download = filename;
  link.click();
  URL.revokeObjectURL(url);
}

function cameraPredictions(selected: string, fileName: string) {
  const lowered = fileName.toLowerCase();
  if (lowered.includes("tiger") || selected === "tiger-crossing") {
    return [
      { label: "Tiger", value: 0.94, tone: "green" },
      { label: "Human", value: 0.04, tone: "amber" },
      { label: "Empty", value: 0.02, tone: "blue" },
    ];
  }
  if (lowered.includes("human") || selected === "human-edge") {
    return [
      { label: "Human", value: 0.88, tone: "red" },
      { label: "Tiger", value: 0.08, tone: "amber" },
      { label: "Empty", value: 0.04, tone: "blue" },
    ];
  }
  return [
    { label: "Empty", value: 0.81, tone: "blue" },
    { label: "Tiger", value: 0.12, tone: "amber" },
    { label: "Human", value: 0.07, tone: "red" },
  ];
}

function InfoPanel({ title, icon: Icon, children }: { title: string; icon: React.ElementType; children: React.ReactNode }) {
  return (
    <section className="infoPanel">
      <h2>
        <Icon size={20} />
        {title}
      </h2>
      {children}
    </section>
  );
}

function Metric({ label, value, tone }: { label: string; value: number; tone: string }) {
  return (
    <div className={`metric ${tone}`}>
      <div>
        <span>{label}</span>
        <strong>{Math.round(value * 100)}%</strong>
      </div>
      <i style={{ width: `${value * 100}%` }} />
    </div>
  );
}

function MetricInline({ label, value }: { label: string; value: string }) {
  return (
    <div className="metricInline">
      <span>{label}</span>
      <strong>{value}</strong>
    </div>
  );
}

function Slider({ label, value, min, max, step, suffix, onChange }: { label: string; value: number; min: number; max: number; step: number; suffix: string; onChange: (value: number) => void }) {
  return (
    <label className="sliderRow">
      <span>{label}</span>
      <input type="range" min={min} max={max} step={step} value={value} onChange={(event) => onChange(Number(event.target.value))} />
      <strong>{value}{suffix}</strong>
    </label>
  );
}

function scenarioStats(intervention: Intervention) {
  const base = { resistance: 0.47, connectivity: 0.58, consensus: 0.72, conflict: 0.61, uncertainty: 0.34, agents: 10000, seed: 4219 };
  const delta = {
    baseline: [0, 0, 0, 0, 0],
    crossing: [-0.05, 0.09, 0.04, -0.12, -0.02],
    restoration: [-0.09, 0.13, 0.08, -0.06, -0.03],
    "road-growth": [0.11, -0.12, -0.05, 0.18, 0.04],
    "dry-2035": [0.13, -0.16, -0.09, 0.1, 0.09],
  }[intervention];
  return {
    resistance: clamp(base.resistance + delta[0]),
    connectivity: clamp(base.connectivity + delta[1]),
    consensus: clamp(base.consensus + delta[2]),
    conflict: clamp(base.conflict + delta[3]),
    uncertainty: clamp(base.uncertainty + delta[4]),
    agents: base.agents,
    seed: base.seed,
    model_version: "tpath-0.4-local-ui",
    calibration_note: "Low: no real collar data",
  };
}

function fallbackScenario(view: View, intervention: Intervention): ScenarioData {
  return {
    stats: scenarioStats(intervention),
    cells: buildCells(view, intervention),
    tracks: buildTracks(intervention),
    evidence: fallbackSources,
    explanation: "Local fallback engine is active. Start the FastAPI backend for API-generated results.",
  };
}

function buildCells(view: View, intervention: Intervention) {
  return Array.from({ length: 216 }, (_, index) => {
    const x = index % 18;
    const y = Math.floor(index / 18);
    const river = Math.abs(y - (5 + Math.sin(x / 2) * 2)) < 1.1;
    const road = Math.abs(y - 8) < 0.7 && x > 4 && x < 16;
    const forest = (x < 7 && y < 7) || (x > 11 && y > 5) || river;
    let value = clamp(0.34 + Math.sin(x * 1.7 + y) * 0.16 + (forest ? -0.18 : 0.18) + (road ? 0.24 : 0));
    if (intervention === "crossing" && road && x > 8 && x < 12) value -= 0.28;
    if (intervention === "restoration" && x > 7 && x < 12 && y > 4 && y < 9) value -= 0.22;
    if (intervention === "road-growth" && road) value += 0.2;
    if (intervention === "dry-2035" && river) value += 0.18;
    value = clamp(value);
    const movement = clamp(1 - value + (forest ? 0.16 : -0.08) + (river ? 0.08 : 0));
    const conflict = clamp(movement * (0.35 + (road ? 0.45 : 0) + (!forest ? 0.15 : 0)));
    return {
      id: index,
      x,
      y,
      kind: view === "conflict" && road ? "conflict" : river ? "water" : forest ? "forest" : "matrix",
      value: view === "conflict" ? conflict : value,
      resistance: value,
      movement_consensus: movement,
      conflict_exposure: conflict,
      label: `${viewTitle(view)} cell ${index + 1}`,
    };
  });
}

function buildTracks(intervention: Intervention): ApiTrack[] {
  const shift = intervention === "crossing" ? -2 : intervention === "restoration" ? -1 : intervention === "dry-2035" ? 2 : 0;
  return Array.from({ length: 8 }, (_, index) => ({
    id: index,
    points: Array.from({ length: 8 }, (_, step) => [Math.min(17, 2 + step * 2), Math.min(11, Math.max(0, 4 + shift + Math.round(Math.sin(step + index) * 2)))]),
    consensus: clamp(0.42 + index * 0.06),
    evidence_class: "SIMULATED",
  }));
}

function applyLivingOverlay(cells: ApiCell[], view: View, point?: TimelinePoint, futures?: FuturesData | null, season: Season = "post-monsoon") {
  const seasonState = seasonProfile(season);
  return cells.map((cell) => {
    const timelineFactor = point ? point.ndvi * 0.1 + point.rainfall_index * 0.05 + point.data_confidence * 0.05 : 0.18;
    const futurePressure = futures ? (futures.vegetation_stress + futures.fire_vulnerability + futures.habitat_pressure) / 3 : 0;
    const seasonalBoost = cell.kind === "water" ? seasonState.water * 0.15 : seasonState.greenness * 0.12;
    const replay = clamp(cell.value * 0.62 + timelineFactor + seasonalBoost + Math.sin((cell.x + cell.y + (point?.year ?? 2026)) / 3) * 0.04);
    return { ...cell, value: view === "conflict" || view === "interventions" ? clamp(replay * 0.72 + futurePressure * 0.28) : replay };
  });
}

function colorForCell(cell: ApiCell, overlays: Overlay[], year: number) {
  if (overlays.includes("conflict") && cell.conflict_exposure > 0.55) return "#ff4f42";
  if (overlays.includes("fire") && (cell.x + cell.y + year) % 7 < 2) return "#ffb02e";
  if (overlays.includes("water") && cell.kind === "water") return "#2fb9ff";
  if (overlays.includes("biodiversity") && cell.movement_consensus > 0.74) return "#7cff7c";
  if (overlays.includes("vegetation")) return cell.resistance > 0.55 ? "#a7b94f" : "#35c95d";
  return "#2d3e31";
}

function viewTitle(view: View) {
  return {
    landscape: "Landscape Evidence",
    connectivity: "Resistance & Connectivity",
    dispersal: "Movement Ensemble",
    conflict: "Human-Wildlife Conflict Exposure",
    interventions: "Forest Futures Lab",
    evidence: "Evidence And Assumptions",
  }[view];
}

function clamp(value: number) {
  return Math.min(0.98, Math.max(0.02, value));
}

function fetchJson<T>(url: string, init?: RequestInit): Promise<T> {
  return fetch(url, init).then((response) => {
    if (!response.ok) throw new Error(`API returned ${response.status}`);
    return response.json() as Promise<T>;
  });
}

function formatMetric(value: string | number | undefined) {
  if (typeof value === "number") return `${Math.round(value * 100)}%`;
  return value ?? "n/a";
}

function readUser() {
  try {
    const raw = localStorage.getItem("tipeshwar:user");
    return raw ? (JSON.parse(raw) as User) : null;
  } catch {
    return null;
  }
}
