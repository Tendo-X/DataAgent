import axios from 'axios';

// 创建axios实例
const api = axios.create({
  baseURL: process.env.REACT_APP_API_URL || 'http://localhost:8000',
  timeout: 10000,
  headers: {
    'Content-Type': 'application/json',
  },
});

// 请求拦截器
api.interceptors.request.use(
  (config) => {
    console.log('API Request:', config.method?.toUpperCase(), config.url);
    return config;
  },
  (error) => {
    console.error('API Request Error:', error);
    return Promise.reject(error);
  }
);

// 响应拦截器
api.interceptors.response.use(
  (response) => {
    console.log('API Response:', response.status, response.config.url);
    return response;
  },
  (error) => {
    console.error('API Response Error:', error.response?.status, error.message);
    return Promise.reject(error);
  }
);

// 数据库管理API
export const databaseAPI = {
  // 获取所有数据库连接
  getDatabases: () => api.get('/api/databases/'),
  
  // 获取特定数据库连接
  getDatabase: (id) => api.get(`/api/databases/${id}`),
  
  // 创建数据库连接
  createDatabase: (data) => api.post('/api/databases/', data),
  
  // 更新数据库连接
  updateDatabase: (id, data) => api.put(`/api/databases/${id}`, data),
  
  // 删除数据库连接
  deleteDatabase: (id) => api.delete(`/api/databases/${id}`),
  
  // 测试数据库连接
  testConnection: (id) => api.post(`/api/databases/${id}/test`),
};

// 元数据管理API
export const metadataAPI = {
  // 扫描数据库元数据
  scanMetadata: (connectionId) => api.post(`/api/metadata/${connectionId}/scan`),
  
  // 获取数据库表列表
  getTables: (connectionId) => api.get(`/api/metadata/${connectionId}/tables`),
  
  // 获取表字段信息
  getTableColumns: (connectionId, tableId) => 
    api.get(`/api/metadata/${connectionId}/tables/${tableId}/columns`),
  
  // 预览表数据
  previewTableData: (connectionId, tableId, limit = 10) => 
    api.get(`/api/metadata/${connectionId}/tables/${tableId}/preview?limit=${limit}`),
};

// 同步管理API
export const syncAPI = {
  // 获取所有同步任务
  getSyncTasks: () => api.get('/api/sync/tasks'),
  
  // 创建同步任务
  createSyncTask: (data) => api.post('/api/sync/tasks', data),
  
  // 启动同步任务
  startSyncTask: (taskId) => api.post(`/api/sync/tasks/${taskId}/start`),
  
  // 停止同步任务
  stopSyncTask: (taskId) => api.post(`/api/sync/tasks/${taskId}/stop`),
  
  // 获取同步作业历史
  getSyncJobs: (taskId) => api.get(`/api/sync/tasks/${taskId}/jobs`),
};

// 数仓管理API
export const warehouseAPI = {
  // 获取所有数仓表
  getWarehouseTables: (layerName) => 
    api.get(`/api/warehouse/tables${layerName ? `?layer_name=${layerName}` : ''}`),
  
  // 创建数仓表
  createWarehouseTable: (data) => api.post('/api/warehouse/tables', data),
  
  // 自动设计数仓分层
  designWarehouseLayers: () => api.post('/api/warehouse/design'),
  
  // 生成数仓表
  generateWarehouseTable: (tableId) => 
    api.post(`/api/warehouse/tables/${tableId}/generate`),
  
  // 获取数仓分层信息
  getWarehouseLayers: () => api.get('/api/warehouse/layers'),
};

// 系统API
export const systemAPI = {
  // 健康检查
  healthCheck: () => api.get('/health'),
  
  // 获取系统信息
  getSystemInfo: () => api.get('/'),
};

export default api;
