import React from "react";
import { QRCodeSVG } from "qrcode.react";
import "./InstallApp.css";

const APK_URL =
  "https://github.com/kanishka533/genescope-pipeline/releases/download/v3.0.0/GeneScope-v3.0.0.apk";

function InstallApp() {
  return (
    <div className="install-app-card">
      <h3>Install GeneScope App</h3>

      <p>Get GeneScope on your Android phone.</p>

      <div className="install-app-qr">
        <QRCodeSVG
          value={APK_URL}
          size={150}
          level="H"
          marginSize={4}
        />
      </div>

      <p className="install-app-hint">
        Scan the QR code using your phone camera.
      </p>

      <a
        href={APK_URL}
        className="install-app-button"
        target="_blank"
        rel="noopener noreferrer"
      >
        Download APK
      </a>

      <small>Android â€¢ Version 3.0.0</small>
    </div>
  );
}

export default InstallApp;
