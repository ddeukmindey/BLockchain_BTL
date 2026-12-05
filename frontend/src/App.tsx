import { useEffect, useState } from "react";
import { checkHealth } from "./api/client";
import { KeyGenPage } from "./modules/signing/KeyGenPage";
import { SignPage } from "./modules/signing/SignPage";
import { AttackSimPage } from "./modules/verification/AttackSimPage";
import { VerifyPage } from "./modules/verification/VerifyPage";
import "./App.css";

type ScreenKey = "keygen" | "sign" | "verify" | "attack";

const SCREENS: { key: ScreenKey; label: string; moduleTag: string }[] = [
  { key: "keygen", label: "1. Tạo danh tính khóa", moduleTag: "Module 1 – Khách hàng" },
  { key: "sign", label: "2. Ký nhận đơn hàng", moduleTag: "Module 1 – Khách hàng" },
  { key: "verify", label: "3. Đối soát biên nhận", moduleTag: "Module 2 – Hệ thống" },
  { key: "attack", label: "4. Mô phỏng Shipper giả", moduleTag: "Module 2 – Hệ thống" },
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
          <h1>Xác thực Biên nhận Giao hàng bằng Chữ ký số</h1>
          <p className="muted">
            CSE465 Đề K – Mô hình 1 Mã đơn hàng · 1 Chữ ký duy nhất (Python FastAPI + React TS)
          </p>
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
