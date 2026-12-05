import { useEffect, useState } from "react";
import { checkHealth } from "./api/client";
import { KeyGenPage } from "./modules/signing/KeyGenPage";
import { SignPage } from "./modules/signing/SignPage";
import { AttackSimPage } from "./modules/verification/AttackSimPage";
import { VerifyPage } from "./modules/verification/VerifyPage";
import "./App.css";

type ScreenKey = "keygen" | "sign" | "verify" | "attack";

const SCREENS: { key: ScreenKey; label: string; moduleTag: string }[] = [
  { key: "keygen", label: "1. Tạo cặp khóa", moduleTag: "Module 1" },
  { key: "sign", label: "2. Ký số dữ liệu", moduleTag: "Module 1" },
  { key: "verify", label: "3. Xác minh chữ ký", moduleTag: "Module 2" },
  { key: "attack", label: "4. Giả lập tấn công", moduleTag: "Module 2" },
];

export function App() {
  const [active, setActive] = useState<ScreenKey>("keygen");
  const [backendStatus, setBackendStatus] = useState<string>("Đang kiểm tra API...");

  useEffect(() => {
    checkHealth()
      .then((res) => setBackendStatus(`BE: ${res.status} (${res.algorithms.join(", ")})`))
      .catch(() => setBackendStatus("BE: chưa kết nối (chạy .\\scripts\\dev.ps1)"));
  }, []);

  return (
    <div className="container">
      <header className="topbar">
        <div>
          <h1>CSE465 Đề K – Tạo &amp; Xác minh Chữ ký số</h1>
          <p className="muted">Back-end: Python (FastAPI) | Front-end: TypeScript (React)</p>
        </div>
        <span className="status-pill">{backendStatus}</span>
      </header>

      <nav className="nav-tabs" aria-label="Module navigation">
        {SCREENS.map((item) => (
          <button
            key={item.key}
            type="button"
            className={active === item.key ? "nav-btn active" : "nav-btn"}
            onClick={() => setActive(item.key)}
          >
            <small>{item.moduleTag}</small>
            <span>{item.label}</span>
          </button>
        ))}
      </nav>

      <main>
        {active === "keygen" && <KeyGenPage />}
        {active === "sign" && <SignPage />}
        {active === "verify" && <VerifyPage />}
        {active === "attack" && <AttackSimPage />}
      </main>
    </div>
  );
}

export default App;
