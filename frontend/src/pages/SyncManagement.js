import React, { useState, useEffect } from 'react';
import { 
  Card, 
  Table, 
  Button, 
  Space, 
  Modal, 
  Form, 
  Input, 
  Select, 
  message,
  Popconfirm,
  Tag,
  Progress
} from 'antd';
import { 
  SyncOutlined, 
  PlayCircleOutlined, 
  PauseCircleOutlined,
  ReloadOutlined,
  EyeOutlined
} from '@ant-design/icons';
import { syncAPI, databaseAPI } from '../services/api';

const { Option } = Select;

const SyncManagement = () => {
  const [syncTasks, setSyncTasks] = useState([]);
  const [databases, setDatabases] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchSyncTasks();
    fetchDatabases();
  }, []);

  const fetchSyncTasks = async () => {
    setLoading(true);
    try {
      const response = await syncAPI.getSyncTasks();
      setSyncTasks(response.data || []);
    } catch (error) {
      console.error('获取同步任务列表失败:', error);
      message.error('获取同步任务列表失败');
    } finally {
      setLoading(false);
    }
  };

  const fetchDatabases = async () => {
    try {
      const response = await databaseAPI.getDatabases();
      setDatabases(response.data || []);
    } catch (error) {
      console.error('获取数据库列表失败:', error);
    }
  };

  const handleStart = async (record) => {
    try {
      await syncAPI.startSyncTask(record.id);
      message.success(`任务 ${record.task_name} 已启动`);
      fetchSyncTasks();
    } catch (error) {
      console.error('启动任务失败:', error);
      message.error('启动任务失败');
    }
  };

  const handleStop = async (record) => {
    try {
      await syncAPI.stopSyncTask(record.id);
      message.success(`任务 ${record.task_name} 已停止`);
      fetchSyncTasks();
    } catch (error) {
      console.error('停止任务失败:', error);
      message.error('停止任务失败');
    }
  };

  const handleCreate = () => {
    setEditingRecord(null);
    form.resetFields();
    setModalVisible(true);
  };

  const handleModalOk = async () => {
    try {
      const values = await form.validateFields();
      await syncAPI.createSyncTask(values);
      message.success('创建成功');
      setModalVisible(false);
      form.resetFields();
      fetchSyncTasks();
    } catch (error) {
      console.error('创建失败:', error);
      message.error('创建失败');
    }
  };

  const getStatusIcon = (status) => {
    switch (status) {
      case 'success':
        return <Tag color="green">成功</Tag>;
      case 'running':
        return <Tag color="blue">运行中</Tag>;
      case 'failed':
        return <Tag color="red">失败</Tag>;
      default:
        return <Tag color="default">未知</Tag>;
    }
  };

  const columns = [
    {
      title: '任务名称',
      dataIndex: 'task_name',
      key: 'task_name',
    },
    {
      title: '同步类型',
      dataIndex: 'sync_type',
      key: 'sync_type',
      render: (type) => (
        <Tag color={type === 'full' ? 'blue' : 'green'}>
          {type === 'full' ? '全量' : '增量'}
        </Tag>
      ),
    },
    {
      title: '调度时间',
      dataIndex: 'sync_schedule',
      key: 'sync_schedule',
    },
    {
      title: '状态',
      dataIndex: 'status',
      key: 'status',
      render: (status) => getStatusIcon(status),
    },
    {
      title: '最后运行',
      dataIndex: 'last_sync_time',
      key: 'last_sync_time',
      render: (time) => time ? new Date(time).toLocaleString() : '未运行',
    },
    {
      title: '下次运行',
      dataIndex: 'next_sync_time',
      key: 'next_sync_time',
      render: (time) => time ? new Date(time).toLocaleString() : '-',
    },
    {
      title: '操作',
      key: 'action',
      render: (_, record) => (
        <Space>
          <Button 
            type="link" 
            icon={<EyeOutlined />}
            size="small"
          >
            查看
          </Button>
          {record.is_active ? (
            <Button 
              type="link" 
              icon={<PauseCircleOutlined />}
              size="small"
              onClick={() => handleStop(record)}
            >
              停止
            </Button>
          ) : (
            <Button 
              type="link" 
              icon={<PlayCircleOutlined />}
              size="small"
              onClick={() => handleStart(record)}
            >
              启动
            </Button>
          )}
          <Button 
            type="link" 
            icon={<ReloadOutlined />}
            size="small"
            onClick={fetchSyncTasks}
          >
            刷新
          </Button>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <h1 style={{ margin: 0, fontSize: 24, fontWeight: 600 }}>同步管理</h1>
        <p style={{ margin: '8px 0 0 0', color: '#666' }}>
          管理数据同步任务和调度
        </p>
      </div>

      <Card>
        <div style={{ marginBottom: 16 }}>
          <Button 
            type="primary" 
            icon={<SyncOutlined />}
            onClick={handleCreate}
          >
            创建同步任务
          </Button>
        </div>

        <Table
          columns={columns}
          dataSource={syncTasks}
          loading={loading}
          rowKey="id"
          pagination={{
            showSizeChanger: true,
            showQuickJumper: true,
            showTotal: (total) => `共 ${total} 条记录`,
          }}
        />
      </Card>

      <Modal
        title="创建同步任务"
        open={modalVisible}
        onOk={handleModalOk}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            sync_type: 'incremental',
            sync_schedule: '0 2 * * *'
          }}
        >
          <Form.Item
            name="task_name"
            label="任务名称"
            rules={[{ required: true, message: '请输入任务名称' }]}
          >
            <Input placeholder="请输入任务名称" />
          </Form.Item>

          <Form.Item
            name="connection_id"
            label="数据库连接"
            rules={[{ required: true, message: '请选择数据库连接' }]}
          >
            <Select placeholder="请选择数据库连接">
              {databases.map(db => (
                <Option key={db.id} value={db.id}>
                  {db.name} ({db.db_type})
                </Option>
              ))}
            </Select>
          </Form.Item>

          <Form.Item
            name="sync_type"
            label="同步类型"
            rules={[{ required: true, message: '请选择同步类型' }]}
          >
            <Select>
              <Option value="full">全量同步</Option>
              <Option value="incremental">增量同步</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="sync_schedule"
            label="调度时间"
            rules={[{ required: true, message: '请输入调度时间' }]}
          >
            <Input placeholder="Cron表达式，如：0 2 * * *" />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default SyncManagement;
