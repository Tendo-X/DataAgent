import React from 'react';
import { BrowserRouter as Router, Routes, Route } from 'react-router-dom';
import { ConfigProvider } from 'antd';
import zhCN from 'antd/locale/zh_CN';
import Layout from './components/Layout';
import Dashboard from './pages/Dashboard';
import DatabaseManagement from './pages/DatabaseManagement';
import SyncManagement from './pages/SyncManagement';
import WarehouseManagement from './pages/WarehouseManagement';
import './App.css';

function App() {
  return (
    <ConfigProvider locale={zhCN}>
      <Router>
        <Layout>
          <Routes>
            <Route path="/" element={<Dashboard />} />
            <Route path="/databases" element={<DatabaseManagement />} />
            <Route path="/sync" element={<SyncManagement />} />
            <Route path="/warehouse" element={<WarehouseManagement />} />
          </Routes>
        </Layout>
      </Router>
    </ConfigProvider>
  );
}

export default App;
