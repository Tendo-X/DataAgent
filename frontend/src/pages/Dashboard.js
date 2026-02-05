import React, { useState, useEffect } from 'react';
import { Row, Col, Card, Statistic, Table, Progress, Button, Space, message } from 'antd';
import { 
  DatabaseOutlined, 
  SyncOutlined, 
  TableOutlined, 
  CheckCircleOutlined,
  ClockCircleOutlined,
  ExclamationCircleOutlined
} from '@ant-design/icons';
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer } from 'recharts';
import { databaseAPI, syncAPI, warehouseAPI } from '../services/api';

const Dashboard = () => {
  const [loading, setLoading] = useState(true);
  const [stats, setStats] = useState({
    totalDatabases: 0,
    totalTables: 0,
    activeSyncTasks: 0,
    warehouseTables: 0
  });
  const [syncTasksData, setSyncTasksData] = useState([]);

  useEffect(() => {
    fetchDashboardData();
  }, []);

  const fetchDashboardData = async () => {
    setLoading(true);
    try {
      // 并行获取所有数据
      const [databasesRes, syncTasksRes, warehouseTablesRes] = await Promise.all([
        databaseAPI.getDatabases().catch(() => ({ data: [] })),
        syncAPI.getSyncTasks().catch(() => ({ data: [] })),
        warehouseAPI.getWarehouseTables().catch(() => ({ data: [] }))
      ]);

      const databases = databasesRes.data || [];
      const syncTasks = syncTasksRes.data || [];
      const warehouseTables = warehouseTablesRes.data || [];

      // 计算统计数据
      setStats({
        totalDatabases: databases.length,
        totalTables: databases.length * 10, // 假设每个数据库平均10个表
        activeSyncTasks: syncTasks.filter(task => task.is_active).length,
        warehouseTables: warehouseTables.length
      });

      // 处理同步任务数据
      const processedSyncTasks = syncTasks.map(task => ({
        key: task.id,
        taskName: task.task_name,
        source: 'Database', // 这里可以从关联的数据库获取
        target: 'Doris',
        status: task.status || 'pending',
        progress: 75, // 这里可以从实际的作业状态获取
        lastRun: task.last_sync_time || '未运行'
      }));
      setSyncTasksData(processedSyncTasks);

    } catch (error) {
      console.error('获取仪表盘数据失败:', error);
      message.error('获取仪表盘数据失败');
    } finally {
      setLoading(false);
    }
  };

  const chartData = [
    { name: '00:00', value: 100 },
    { name: '04:00', value: 120 },
    { name: '08:00', value: 150 },
    { name: '12:00', value: 180 },
    { name: '16:00', value: 200 },
    { name: '20:00', value: 160 }
  ];

  const getStatusIcon = (status) => {
    switch (status) {
      case 'success':
        return <CheckCircleOutlined style={{ color: '#52c41a' }} />;
      case 'running':
        return <ClockCircleOutlined style={{ color: '#1890ff' }} />;
      case 'failed':
        return <ExclamationCircleOutlined style={{ color: '#ff4d4f' }} />;
      default:
        return <ClockCircleOutlined />;
    }
  };

  const columns = [
    {
      title: '任务名称',
      dataIndex: 'taskName',
      key: 'taskName',
    },
    {
      title: '数据源',
      dataIndex: 'source',
      key: 'source',
    },
    {
      title: '目标库',
      dataIndex: 'target',
      key: 'target',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => (
        <Space>
          {getStatusIcon(status)}
          {status === 'running' ? '运行中' : 
           status === 'success' ? '成功' : '失败'}
        </Space>
      ),
    },
    {
      title: '进度',
      dataIndex: 'progress',
      key: 'progress',
      render: (progress) => <Progress percent={progress} size="small" />,
    },
    {
      title: '最后运行',
      dataIndex: 'lastRun',
      key: 'lastRun',
    },
    {
      title: '操作',
      key: 'action',
      render: () => (
        <Space>
          <Button type="link" size="small">查看</Button>
          <Button type="link" size="small">停止</Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <h1 style={{ margin: 0, fontSize: 24, fontWeight: 600 }}>仪表盘</h1>
        <p style={{ margin: '8px 0 0 0', color: '#666' }}>
          欢迎使用DataAgent自动数仓搭建系统
        </p>
      </div>

      {/* 统计卡片 */}
      <Row gutter={[16, 16]} style={{ marginBottom: 24 }}>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stats-card" loading={loading}>
            <Statistic
              title="数据库连接"
              value={stats.totalDatabases}
              prefix={<DatabaseOutlined />}
              valueStyle={{ color: '#1890ff' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stats-card" loading={loading}>
            <Statistic
              title="数据表总数"
              value={stats.totalTables}
              prefix={<TableOutlined />}
              valueStyle={{ color: '#52c41a' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stats-card" loading={loading}>
            <Statistic
              title="活跃同步任务"
              value={stats.activeSyncTasks}
              prefix={<SyncOutlined />}
              valueStyle={{ color: '#faad14' }}
            />
          </Card>
        </Col>
        <Col xs={24} sm={12} lg={6}>
          <Card className="stats-card" loading={loading}>
            <Statistic
              title="数仓表数量"
              value={stats.warehouseTables}
              prefix={<TableOutlined />}
              valueStyle={{ color: '#722ed1' }}
            />
          </Card>
        </Col>
      </Row>

      <Row gutter={[16, 16]}>
        {/* 同步任务状态 */}
        <Col xs={24} lg={16}>
          <Card 
            title="同步任务状态" 
            extra={<Button type="link" onClick={fetchDashboardData}>刷新</Button>}
            loading={loading}
          >
            <Table
              columns={columns}
              dataSource={syncTasksData}
              pagination={false}
              size="small"
            />
          </Card>
        </Col>

        {/* 系统监控图表 */}
        <Col xs={24} lg={8}>
          <Card title="系统监控">
            <ResponsiveContainer width="100%" height={300}>
              <LineChart data={chartData}>
                <CartesianGrid strokeDasharray="3 3" />
                <XAxis dataKey="name" />
                <YAxis />
                <Tooltip />
                <Line 
                  type="monotone" 
                  dataKey="value" 
                  stroke="#1890ff" 
                  strokeWidth={2}
                  dot={{ fill: '#1890ff' }}
                />
              </LineChart>
            </ResponsiveContainer>
          </Card>
        </Col>
      </Row>
    </div>
  );
};

export default Dashboard;
