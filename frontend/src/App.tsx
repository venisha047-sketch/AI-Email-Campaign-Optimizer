import { Navigate, Route, Routes } from "react-router-dom";
import Layout from "./components/layout/Layout";
import DashboardPage from "./pages/DashboardPage";
import HistoryPage from "./pages/HistoryPage";
import OptimizePage from "./pages/OptimizePage";
import ResultsPage from "./pages/ResultsPage";
import UploadPage from "./pages/UploadPage";

const App = () => (
  <Routes>
    <Route element={<Layout />}>
      <Route path="/" element={<UploadPage />} />
      <Route path="/dashboard" element={<DashboardPage />} />
      <Route path="/optimize" element={<OptimizePage />} />
      <Route path="/results/:sessionId" element={<ResultsPage />} />
      <Route path="/history" element={<HistoryPage />} />
      <Route path="*" element={<Navigate replace to="/" />} />
    </Route>
  </Routes>
);

export default App;

