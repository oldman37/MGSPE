import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { Dashboard } from './pages/Dashboard';
import { DataManagementPage } from './pages/DataManagementPage';

function App() {
  return (
    <Router>
      <Routes>
        <Route path="/" element={<Dashboard />} />
        <Route path="/data-management" element={<DataManagementPage />} />
      </Routes>
    </Router>
  );
}

export default App
