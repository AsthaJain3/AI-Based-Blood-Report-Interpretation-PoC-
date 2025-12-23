import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import Dashboard from './pages/Dashboard.jsx';
import Report from './pages/Report.jsx';

function App() {
  return (
    <>
      <div className="app-bg"></div>
      <div className="app-content">
        <Router>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/report" element={<Report />} />
          </Routes>
        </Router>
      </div>
    </>
  );
}

export default App;
