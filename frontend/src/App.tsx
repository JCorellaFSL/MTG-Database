import { useState, useEffect } from "react";
import reactLogo from "./assets/react.svg";
import { invoke } from "@tauri-apps/api/core";
import { ApiService } from "./services";
import { SearchPage } from "./components";
import "./App.css";

// Create API service instance for testing
const apiService = new ApiService();

function App() {
  const [greetMsg, setGreetMsg] = useState("");
  const [name, setName] = useState("");
  const [backendStatus, setBackendStatus] = useState<{
    connected: boolean;
    message: string;
    health?: any;
  }>({ connected: false, message: "Checking backend connection..." });
  const [showSearch, setShowSearch] = useState(false);

  // Test backend connection on component mount
  useEffect(() => {
    testBackendConnection();
  }, []);

  async function greet() {
    // Learn more about Tauri commands at https://tauri.app/develop/calling-rust/
    setGreetMsg(await invoke("greet", { name }));
  }

  async function testBackendConnection() {
    try {
      console.log("Testing backend connection...");
      
      // Test root endpoint
      const rootResponse = await apiService.getRoot();
      console.log("Root response:", rootResponse);
      
      // Test health endpoint
      const healthResponse = await apiService.healthCheck();
      console.log("Health response:", healthResponse);
      
      setBackendStatus({
        connected: true,
        message: "✅ Backend connected successfully!",
        health: healthResponse
      });
      
    } catch (error) {
      console.error("Backend connection failed:", error);
      setBackendStatus({
        connected: false,
        message: "❌ Backend connection failed. Make sure the Python backend is running on http://localhost:8000"
      });
    }
  }

  // Show search interface if backend is connected
  if (showSearch && backendStatus.connected) {
    return <SearchPage />;
  }

  return (
    <main className="container">
      <h1>MTG Master Suite</h1>
      <p className="subtitle">Tauri + React + Python FastAPI</p>

      {/* Backend Connection Status */}
      <div className="backend-status">
        <h3>Backend Connection Status</h3>
        <p className={backendStatus.connected ? "status-success" : "status-error"}>
          {backendStatus.message}
        </p>
        {backendStatus.health && (
          <div className="health-details">
            <p><strong>Version:</strong> {backendStatus.health.version}</p>
            <p><strong>Database:</strong> {backendStatus.health.database}</p>
            <p><strong>AI Service:</strong> {backendStatus.health.ai_service}</p>
          </div>
        )}
        <div className="flex gap-2 mt-3">
          <button onClick={testBackendConnection} className="btn-test">
            🔄 Test Connection
          </button>
          {backendStatus.connected && (
            <button 
              onClick={() => setShowSearch(true)} 
              className="btn-test bg-green-600 hover:bg-green-700"
            >
              🔍 Open Card Search
            </button>
          )}
        </div>
      </div>

      <div className="row">
        <a href="https://vite.dev" target="_blank">
          <img src="/vite.svg" className="logo vite" alt="Vite logo" />
        </a>
        <a href="https://tauri.app" target="_blank">
          <img src="/tauri.svg" className="logo tauri" alt="Tauri logo" />
        </a>
        <a href="https://react.dev" target="_blank">
          <img src={reactLogo} className="logo react" alt="React logo" />
        </a>
      </div>
      <p>MTG Master Suite - Phase 1 Card Search & Database</p>

      {/* Phase 1 Features */}
      {backendStatus.connected && (
        <div className="features-section">
          <h3>🚀 Phase 1 Features Available</h3>
          <ul className="features-list">
            <li>✅ Scryfall API Integration</li>
            <li>✅ Advanced Card Search</li>
            <li>✅ Filter by Colors, CMC, Rarity, Types</li>
            <li>✅ Card Image Display</li>
            <li>✅ Detailed Card Information</li>
            <li>✅ Responsive Grid & List Views</li>
            <li>⏳ Database Import (use API endpoints)</li>
          </ul>
          <p className="text-sm text-gray-600 mt-2">
            Click "Open Card Search" to explore the full search interface!
          </p>
        </div>
      )}

      {/* Tauri Greeting Test */}
      <div className="tauri-test">
        <h3>Tauri Communication Test</h3>
        <form
          className="row"
          onSubmit={(e) => {
            e.preventDefault();
            greet();
          }}
        >
          <input
            id="greet-input"
            onChange={(e) => setName(e.currentTarget.value)}
            placeholder="Enter a name..."
          />
          <button type="submit">Greet via Tauri</button>
        </form>
        <p>{greetMsg}</p>
      </div>

      {/* Back to Search Button */}
      {backendStatus.connected && (
        <div className="text-center mt-6">
          <button 
            onClick={() => setShowSearch(true)}
            className="px-6 py-3 bg-blue-600 text-white rounded-lg hover:bg-blue-700 transition-colors font-medium"
          >
            🃏 Start Searching Cards
          </button>
        </div>
      )}
    </main>
  );
}

export default App;
