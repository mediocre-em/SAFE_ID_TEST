/**
 * SAFE Constitutional AI Dashboard
 * Main Application with Routing
 */

import { Routes, Route, Navigate } from 'react-router-dom';
import Layout from './components/Layout';
import SignalsPage from './pages/SignalsPage';
import SignalDetailPage from './pages/SignalDetailPage';
import DocumentDetailPage from './pages/DocumentDetailPage';
import TTpsPage from './pages/TTpsPage';
import PatternsPage from './pages/PatternsPage';
import SystemsPage from './pages/SystemsPage';
import SiloPage from './pages/SiloPage';
import FusionPage from './pages/FusionPage';
import RiskPage from './pages/RiskPage';
import UploadPage from './pages/UploadPage';
import SourcesPage from './pages/SourcesPage';
import QuarantinePage from './pages/QuarantinePage';
import ConstitutionPage from './pages/ConstitutionPage';

function App() {
  return (
    <Routes>
      <Route path="/" element={<Layout />}>
        {/* Default redirect to Signals */}
        <Route index element={<Navigate to="/signals" replace />} />

        {/* Intelligence */}
        <Route path="signals" element={<SignalsPage />} />
        <Route path="signals/:signalId" element={<SignalDetailPage />} />
        <Route path="documents/:docId" element={<DocumentDetailPage />} />
        <Route path="ttps" element={<TTpsPage />} />
        <Route path="patterns" element={<PatternsPage />} />
        <Route path="systems" element={<SystemsPage />} />

        {/* Silos */}
        <Route path="silos/:siloId" element={<SiloPage />} />

        {/* Fusion */}
        <Route path="fusion" element={<FusionPage />} />
        <Route path="risk" element={<RiskPage />} />

        {/* Data Sources */}
        <Route path="upload" element={<UploadPage />} />
        <Route path="sources" element={<SourcesPage />} />

        {/* Governance */}
        <Route path="quarantine" element={<QuarantinePage />} />

        {/* System */}
        <Route path="constitution" element={<ConstitutionPage />} />
      </Route>
    </Routes>
  );
}

export default App;
