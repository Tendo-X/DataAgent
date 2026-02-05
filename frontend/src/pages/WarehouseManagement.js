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
  Tabs
} from 'antd';
import { 
  TableOutlined, 
  PlusOutlined, 
  EyeOutlined,
  DeleteOutlined,
  SettingOutlined,
  PlayCircleOutlined
} from '@ant-design/icons';
import { warehouseAPI } from '../services/api';

const { Option } = Select;
const { TabPane } = Tabs;

const WarehouseManagement = () => {
  const [warehouseTables, setWarehouseTables] = useState([]);
  const [loading, setLoading] = useState(false);
  const [modalVisible, setModalVisible] = useState(false);
  const [editingRecord, setEditingRecord] = useState(null);
  const [form] = Form.useForm();

  useEffect(() => {
    fetchWarehouseTables();
  }, []);

  const fetchWarehouseTables = async () => {
    setLoading(true);
    try {
      const response = await warehouseAPI.getWarehouseTables();
      setWarehouseTables(response.data || []);
    } catch (error) {
      console.error('获取数仓表列表失败:', error);
      message.error('获取数仓表列表失败');
    } finally {
      setLoading(false);
    }
  };

  const handleDesign = async () => {
    try {
      await warehouseAPI.designWarehouseLayers();
      message.success('数仓分层设计完成');
      fetchWarehouseTables();
    } catch (error) {
      console.error('设计失败:', error);
      message.error('设计失败');
    }
  };

  const handleGenerate = async (record) => {
    try {
      await warehouseAPI.generateWarehouseTable(record.id);
      message.success(`表 ${record.table_name} 生成成功`);
      fetchWarehouseTables();
    } catch (error) {
      console.error('生成失败:', error);
      message.error('生成失败');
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
      await warehouseAPI.createWarehouseTable(values);
      message.success('创建成功');
      setModalVisible(false);
      form.resetFields();
      fetchWarehouseTables();
    } catch (error) {
      console.error('创建失败:', error);
      message.error('创建失败');
    }
  };

  const getLayerColor = (layer) => {
    switch (layer) {
      case 'ODS':
        return 'blue';
      case 'DWD':
        return 'green';
      case 'DWS':
        return 'orange';
      case 'ADS':
        return 'purple';
      default:
        return 'default';
    }
  };

  const columns = [
    {
      title: '表名',
      dataIndex: 'table_name',
      key: 'table_name',
    },
    {
      title: '分层',
      dataIndex: 'layer_name',
      key: 'layer_name',
      render: (layer) => (
        <Tag color={getLayerColor(layer)}>
          {layer}
        </Tag>
      ),
    },
    {
      title: '描述',
      dataIndex: 'table_comment',
      key: 'table_comment',
    },
    {
      title: '状态',
      dataIndex: 'is_active',
      key: 'is_active',
      render: (isActive) => (
        <Tag color={isActive ? 'green' : 'red'}>
          {isActive ? '活跃' : '停用'}
        </Tag>
      ),
    },
    {
      title: '创建时间',
      dataIndex: 'created_at',
      key: 'created_at',
      render: (date) => date ? new Date(date).toLocaleString() : '-',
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
          <Button 
            type="link" 
            icon={<PlayCircleOutlined />}
            size="small"
            onClick={() => handleGenerate(record)}
          >
            生成
          </Button>
          <Button 
            type="link" 
            icon={<SettingOutlined />}
            size="small"
          >
            配置
          </Button>
          <Popconfirm
            title="确定要删除这个表吗？"
            onConfirm={() => message.success('删除成功')}
            okText="确定"
            cancelText="取消"
          >
            <Button 
              type="link" 
              danger 
              icon={<DeleteOutlined />}
              size="small"
            >
              删除
            </Button>
          </Popconfirm>
        </Space>
      ),
    },
  ];

  return (
    <div>
      <div className="page-header">
        <h1 style={{ margin: 0, fontSize: 24, fontWeight: 600 }}>数仓管理</h1>
        <p style={{ margin: '8px 0 0 0', color: '#666' }}>
          管理数据仓库分层和表结构
        </p>
      </div>

      <Card>
        <div style={{ marginBottom: 16 }}>
          <Space>
            <Button 
              type="primary" 
              icon={<TableOutlined />}
              onClick={handleDesign}
            >
              自动设计数仓分层
            </Button>
            <Button 
              icon={<PlusOutlined />}
              onClick={handleCreate}
            >
              创建数仓表
            </Button>
          </Space>
        </div>

        <Tabs defaultActiveKey="all">
          <TabPane tab="全部" key="all">
            <Table
              columns={columns}
              dataSource={warehouseTables}
              loading={loading}
              rowKey="id"
              pagination={{
                showSizeChanger: true,
                showQuickJumper: true,
                showTotal: (total) => `共 ${total} 条记录`,
              }}
            />
          </TabPane>
          <TabPane tab="ODS层" key="ods">
            <Table
              columns={columns}
              dataSource={warehouseTables.filter(t => t.layer_name === 'ODS')}
              loading={loading}
              rowKey="id"
            />
          </TabPane>
          <TabPane tab="DWD层" key="dwd">
            <Table
              columns={columns}
              dataSource={warehouseTables.filter(t => t.layer_name === 'DWD')}
              loading={loading}
              rowKey="id"
            />
          </TabPane>
          <TabPane tab="DWS层" key="dws">
            <Table
              columns={columns}
              dataSource={warehouseTables.filter(t => t.layer_name === 'DWS')}
              loading={loading}
              rowKey="id"
            />
          </TabPane>
          <TabPane tab="ADS层" key="ads">
            <Table
              columns={columns}
              dataSource={warehouseTables.filter(t => t.layer_name === 'ADS')}
              loading={loading}
              rowKey="id"
            />
          </TabPane>
        </Tabs>
      </Card>

      <Modal
        title="创建数仓表"
        open={modalVisible}
        onOk={handleModalOk}
        onCancel={() => setModalVisible(false)}
        width={600}
      >
        <Form
          form={form}
          layout="vertical"
          initialValues={{
            layer_name: 'DWD'
          }}
        >
          <Form.Item
            name="table_name"
            label="表名"
            rules={[{ required: true, message: '请输入表名' }]}
          >
            <Input placeholder="请输入表名" />
          </Form.Item>

          <Form.Item
            name="layer_name"
            label="分层"
            rules={[{ required: true, message: '请选择分层' }]}
          >
            <Select>
              <Option value="ODS">ODS层</Option>
              <Option value="DWD">DWD层</Option>
              <Option value="DWS">DWS层</Option>
              <Option value="ADS">ADS层</Option>
            </Select>
          </Form.Item>

          <Form.Item
            name="table_comment"
            label="表描述"
          >
            <Input.TextArea placeholder="请输入表描述" rows={3} />
          </Form.Item>
        </Form>
      </Modal>
    </div>
  );
};

export default WarehouseManagement;
