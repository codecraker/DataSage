const { useState, useEffect, useCallback, useRef } = React;

// API Configuration
const API_BASE_URL = 'http://localhost:8000/api/v1';

// API Helper Functions
const api = {
  async request(endpoint, options = {}) {
    const url = `${API_BASE_URL}${endpoint}`;
    const response = await fetch(url, {
      headers: {
        'Content-Type': 'application/json',
        ...options.headers,
      },
      ...options,
    });
    
    if (!response.ok) {
      const error = await response.json().catch(() => ({ detail: 'Unknown error' }));
      throw new Error(error.detail || `HTTP ${response.status}`);
    }
    
    return response.json();
  },
  
  get(endpoint) {
    return this.request(endpoint, { method: 'GET' });
  },
  
  post(endpoint, data) {
    return this.request(endpoint, {
      method: 'POST',
      body: JSON.stringify(data),
    });
  },
  
  put(endpoint, data) {
    return this.request(endpoint, {
      method: 'PUT',
      body: JSON.stringify(data),
    });
  },
  
  delete(endpoint) {
    return this.request(endpoint, { method: 'DELETE' });
  },
};

// Icons Component
const Icon = ({ name, className = '' }) => {
  const icons = {
    database: 'fa-database',
    table: 'fa-table',
    column: 'fa-columns',
    query: 'fa-code',
    ai: 'fa-robot',
    connection: 'fa-plug',
    settings: 'fa-cog',
    refresh: 'fa-sync-alt',
    add: 'fa-plus',
    delete: 'fa-trash',
    edit: 'fa-edit',
    check: 'fa-check',
    times: 'fa-times',
    play: 'fa-play',
    stop: 'fa-stop',
    download: 'fa-download',
    search: 'fa-search',
    spinner: 'fa-spinner fa-spin',
    warning: 'fa-exclamation-triangle',
    info: 'fa-info-circle',
    success: 'fa-check-circle',
    error: 'fa-times-circle',
    chart: 'fa-chart-bar',
    file: 'fa-file',
    folder: 'fa-folder',
    key: 'fa-key',
    link: 'fa-link',
    history: 'fa-history',
    lightbulb: 'fa-lightbulb',
  };
  
  return <i className={`fas ${icons[name] || name} ${className}`}></i>;
};

// Loading Component
const Loading = ({ message = 'Loading...' }) => (
  <div className="flex items-center justify-center p-8">
    <div className="text-center">
      <Icon name="spinner" className="text-4xl text-primary-500 mb-4" />
      <p className="text-gray-600">{message}</p>
    </div>
  </div>
);

// Alert Component
const Alert = ({ type = 'info', message, onClose }) => {
  const styles = {
    info: 'bg-blue-50 border-blue-200 text-blue-800',
    success: 'bg-green-50 border-green-200 text-green-800',
    warning: 'bg-yellow-50 border-yellow-200 text-yellow-800',
    error: 'bg-red-50 border-red-200 text-red-800',
  };
  
  const icons = {
    info: 'info',
    success: 'success',
    warning: 'warning',
    error: 'error',
  };
  
  return (
    <div className={`border rounded-lg p-4 mb-4 ${styles[type]}`}>
      <div className="flex items-start">
        <Icon name={icons[type]} className="mt-0.5 mr-3" />
        <div className="flex-1">{message}</div>
        {onClose && (
          <button onClick={onClose} className="ml-4 hover:opacity-70">
            <Icon name="times" />
          </button>
        )}
      </div>
    </div>
  );
};

// Button Component
const Button = ({ 
  children, 
  onClick, 
  variant = 'primary', 
  size = 'md',
  disabled = false,
  loading = false,
  icon = null,
  className = ''
}) => {
  const variants = {
    primary: 'bg-primary-600 hover:bg-primary-700 text-white',
    secondary: 'bg-gray-200 hover:bg-gray-300 text-gray-800',
    success: 'bg-sage-600 hover:bg-sage-700 text-white',
    danger: 'bg-red-500 hover:bg-red-600 text-white',
    ghost: 'hover:bg-gray-100 text-gray-700',
    outline: 'border-2 border-primary-600 text-primary-600 hover:bg-primary-50',
  };
  
  const sizes = {
    sm: 'px-3 py-1.5 text-sm',
    md: 'px-4 py-2',
    lg: 'px-6 py-3 text-lg',
  };
  
  return (
    <button
      onClick={onClick}
      disabled={disabled || loading}
      className={`
        rounded-lg font-medium transition-colors inline-flex items-center justify-center
        disabled:opacity-50 disabled:cursor-not-allowed
        ${variants[variant]} ${sizes[size]} ${className}
      `}
    >
      {loading && <Icon name="spinner" className="mr-2" />}
      {!loading && icon && <Icon name={icon} className="mr-2" />}
      {children}
    </button>
  );
};

// Card Component
const Card = ({ children, className = '', title, actions = null }) => (
  <div className={`bg-white rounded-xl shadow-sm border border-gray-200 ${className}`}>
    {(title || actions) && (
      <div className="px-6 py-4 border-b border-gray-100 flex items-center justify-between">
        {title && <h3 className="text-lg font-semibold text-gray-800">{title}</h3>}
        {actions && <div className="flex items-center gap-2">{actions}</div>}
      </div>
    )}
    <div className="p-6">{children}</div>
  </div>
);

// Modal Component
const Modal = ({ isOpen, onClose, title, children, size = 'md' }) => {
  if (!isOpen) return null;
  
  const sizes = {
    sm: 'max-w-md',
    md: 'max-w-lg',
    lg: 'max-w-2xl',
    xl: 'max-w-4xl',
    full: 'max-w-full mx-4',
  };
  
  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center p-4">
      <div className="absolute inset-0 bg-black/50" onClick={onClose}></div>
      <div className={`relative bg-white rounded-xl shadow-xl w-full ${sizes[size]} max-h-[90vh] overflow-auto`}>
        <div className="flex items-center justify-between p-6 border-b border-gray-100">
          <h2 className="text-xl font-semibold text-gray-800">{title}</h2>
          <button onClick={onClose} className="text-gray-400 hover:text-gray-600">
            <Icon name="times" className="text-xl" />
          </button>
        </div>
        <div className="p-6">{children}</div>
      </div>
    </div>
  );
};

// Badge Component
const Badge = ({ children, variant = 'default' }) => {
  const styles = {
    default: 'bg-gray-100 text-gray-700',
    primary: 'bg-primary-100 text-primary-700',
    success: 'bg-green-100 text-green-700',
    warning: 'bg-yellow-100 text-yellow-700',
    danger: 'bg-red-100 text-red-700',
    info: 'bg-blue-100 text-blue-700',
  };
  
  return (
    <span className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-medium ${styles[variant]}`}>
      {children}
    </span>
  );
};

// Connection Form Component
const ConnectionForm = ({ connection, onSave, onCancel }) => {
  const [formData, setFormData] = useState(connection || {
    name: '',
    description: '',
    connection_type: 'sqlite',
    is_active: true,
    sqlite_details: { path: '' },
    postgresql_details: { host: 'localhost', port: 5432, database: '', username: '', password: '', schema: 'public' },
    s3_details: { bucket: '', region: 'us-east-1', use_iam_role: false },
  });
  
  const connectionTypes = [
    { value: 'sqlite', label: 'SQLite', icon: 'database' },
    { value: 'postgresql', label: 'PostgreSQL', icon: 'database' },
    { value: 'mysql', label: 'MySQL', icon: 'database' },
    { value: 'oracle', label: 'Oracle', icon: 'database' },
    { value: 'teradata', label: 'Teradata', icon: 'database' },
    { value: 'hive', label: 'Apache Hive', icon: 'database' },
    { value: 'spark', label: 'Apache Spark', icon: 'bolt' },
    { value: 's3', label: 'AWS S3', icon: 'cloud' },
    { value: 'hdfs', label: 'HDFS', icon: 'folder' },
    { value: 'iceberg', label: 'Apache Iceberg', icon: 'snowflake' },
  ];
  
  const handleSubmit = (e) => {
    e.preventDefault();
    onSave(formData);
  };
  
  const updateDetail = (type, field, value) => {
    setFormData(prev => ({
      ...prev,
      [`${type}_details`]: {
        ...prev[`${type}_details`],
        [field]: value
      }
    }));
  };
  
  const renderDetailsForm = () => {
    switch (formData.connection_type) {
      case 'sqlite':
        return (
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-1">Database Path</label>
            <input
              type="text"
              value={formData.sqlite_details?.path || ''}
              onChange={(e) => updateDetail('sqlite', 'path', e.target.value)}
              placeholder="/path/to/database.db or :memory:"
              className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
            />
          </div>
        );
      
      case 'postgresql':
        return (
          <div className="space-y-4">
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Host</label>
                <input
                  type="text"
                  value={formData.postgresql_details?.host || ''}
                  onChange={(e) => updateDetail('postgresql', 'host', e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Port</label>
                <input
                  type="number"
                  value={formData.postgresql_details?.port || 5432}
                  onChange={(e) => updateDetail('postgresql', 'port', parseInt(e.target.value))}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Database</label>
              <input
                type="text"
                value={formData.postgresql_details?.database || ''}
                onChange={(e) => updateDetail('postgresql', 'database', e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <div className="grid grid-cols-2 gap-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Username</label>
                <input
                  type="text"
                  value={formData.postgresql_details?.username || ''}
                  onChange={(e) => updateDetail('postgresql', 'username', e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                />
              </div>
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-1">Password</label>
                <input
                  type="password"
                  value={formData.postgresql_details?.password || ''}
                  onChange={(e) => updateDetail('postgresql', 'password', e.target.value)}
                  className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
                />
              </div>
            </div>
          </div>
        );
      
      case 's3':
        return (
          <div className="space-y-4">
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Bucket Name</label>
              <input
                type="text"
                value={formData.s3_details?.bucket || ''}
                onChange={(e) => updateDetail('s3', 'bucket', e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <div>
              <label className="block text-sm font-medium text-gray-700 mb-1">Region</label>
              <input
                type="text"
                value={formData.s3_details?.region || 'us-east-1'}
                onChange={(e) => updateDetail('s3', 'region', e.target.value)}
                className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
              />
            </div>
            <div className="flex items-center">
              <input
                type="checkbox"
                id="use_iam"
                checked={formData.s3_details?.use_iam_role || false}
                onChange={(e) => updateDetail('s3', 'use_iam_role', e.target.checked)}
                className="mr-2"
              />
              <label htmlFor="use_iam" className="text-sm text-gray-700">Use IAM Role</label>
            </div>
          </div>
        );
      
      default:
        return (
          <div className="p-4 bg-yellow-50 rounded-lg">
            <p className="text-yellow-700 text-sm">
              <Icon name="warning" className="mr-2" />
              This connection type requires additional configuration. Please check the backend documentation.
            </p>
          </div>
        );
    }
  };
  
  return (
    <form onSubmit={handleSubmit} className="space-y-6">
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Connection Name</label>
        <input
          type="text"
          value={formData.name}
          onChange={(e) => setFormData({ ...formData, name: e.target.value })}
          required
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent"
          placeholder="My Database Connection"
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-1">Description</label>
        <textarea
          value={formData.description || ''}
          onChange={(e) => setFormData({ ...formData, description: e.target.value })}
          rows={2}
          className="w-full px-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
          placeholder="Optional description..."
        />
      </div>
      
      <div>
        <label className="block text-sm font-medium text-gray-700 mb-2">Connection Type</label>
        <div className="grid grid-cols-3 gap-3">
          {connectionTypes.map((type) => (
            <button
              key={type.value}
              type="button"
              onClick={() => setFormData({ ...formData, connection_type: type.value })}
              className={`
                p-3 rounded-lg border-2 text-left transition-all
                ${formData.connection_type === type.value
                  ? 'border-primary-500 bg-primary-50 text-primary-700'
                  : 'border-gray-200 hover:border-gray-300 text-gray-700'
                }
              `}
            >
              <Icon name={type.icon} className="mb-1" />
              <div className="text-sm font-medium">{type.label}</div>
            </button>
          ))}
        </div>
      </div>
      
      <div className="border-t border-gray-200 pt-4">
        <h4 className="text-sm font-medium text-gray-700 mb-3">Connection Details</h4>
        {renderDetailsForm()}
      </div>
      
      <div className="flex justify-end gap-3 pt-4 border-t border-gray-200">
        <Button variant="ghost" onClick={onCancel} type="button">Cancel</Button>
        <Button type="submit" icon="check">
          {connection ? 'Update' : 'Create'} Connection
        </Button>
      </div>
    </form>
  );
};

// Query Editor Component
const QueryEditor = ({ connectionId, onResult }) => {
  const [query, setQuery] = useState('');
  const [naturalLanguage, setNaturalLanguage] = useState('');
  const [mode, setMode] = useState('sql'); // 'sql' or 'natural'
  const [loading, setLoading] = useState(false);
  const [generatedQuery, setGeneratedQuery] = useState(null);
  
  const handleExecute = async () => {
    setLoading(true);
    try {
      const request = {
        connection_id: connectionId,
        max_results: 1000,
        timeout_seconds: 300,
      };
      
      if (mode === 'sql') {
        request.query = query;
      } else {
        request.natural_language = naturalLanguage;
      }
      
      const result = await api.post('/queries/execute', request);
      setGeneratedQuery(result.generated_query);
      onResult(result);
    } catch (error) {
      onResult({ error: error.message });
    } finally {
      setLoading(false);
    }
  };
  
  const handleGenerate = async () => {
    if (!naturalLanguage.trim()) return;
    
    setLoading(true);
    try {
      const result = await api.post('/queries/generate', {
        connection_id: connectionId,
        question: naturalLanguage,
      });
      
      if (result.success && result.query) {
        setGeneratedQuery(result.query);
        setQuery(result.query.generated_query);
        setMode('sql');
      }
    } catch (error) {
      console.error('Generation failed:', error);
    } finally {
      setLoading(false);
    }
  };
  
  return (
    <div className="space-y-4">
      <div className="flex items-center gap-4 border-b border-gray-200 pb-4">
        <button
          onClick={() => setMode('natural')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors ${
            mode === 'natural'
              ? 'bg-primary-100 text-primary-700'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          <Icon name="ai" />
          Natural Language
        </button>
        <button
          onClick={() => setMode('sql')}
          className={`flex items-center gap-2 px-4 py-2 rounded-lg font-medium transition-colors ${
            mode === 'sql'
              ? 'bg-primary-100 text-primary-700'
              : 'text-gray-600 hover:bg-gray-100'
          }`}
        >
          <Icon name="code" />
          SQL Query
        </button>
      </div>
      
      {mode === 'natural' ? (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              Ask a question about your data
            </label>
            <textarea
              value={naturalLanguage}
              onChange={(e) => setNaturalLanguage(e.target.value)}
              placeholder="e.g., Show me total sales by region for last quarter"
              rows={3}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent text-lg"
            />
          </div>
          <div className="flex gap-3">
            <Button
              onClick={handleGenerate}
              loading={loading}
              disabled={!naturalLanguage.trim()}
              icon="lightbulb"
            >
              Generate SQL
            </Button>
            <Button
              onClick={handleExecute}
              variant="success"
              disabled={!naturalLanguage.trim()}
              icon="play"
            >
              Execute
            </Button>
          </div>
        </div>
      ) : (
        <div className="space-y-4">
          <div>
            <label className="block text-sm font-medium text-gray-700 mb-2">
              SQL Query
            </label>
            <textarea
              value={query}
              onChange={(e) => setQuery(e.target.value)}
              placeholder="SELECT * FROM table_name LIMIT 100"
              rows={6}
              className="w-full px-4 py-3 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500 focus:border-transparent code-block text-sm"
            />
          </div>
          <Button
            onClick={handleExecute}
            loading={loading}
            disabled={!query.trim()}
            variant="success"
            icon="play"
          >
            Execute Query
          </Button>
        </div>
      )}
      
      {generatedQuery && (
        <div className="mt-4 p-4 bg-blue-50 rounded-lg border border-blue-200">
          <div className="flex items-center gap-2 mb-2">
            <Icon name="ai" className="text-blue-600" />
            <span className="font-medium text-blue-800">AI Generated Query</span>
            <Badge variant="info">{Math.round(generatedQuery.confidence_score * 100)}% confidence</Badge>
          </div>
          <p className="text-sm text-blue-700 mb-2">{generatedQuery.explanation}</p>
          <div className="bg-gray-900 text-gray-100 p-3 rounded-lg code-block text-sm overflow-x-auto">
            <pre>{generatedQuery.generated_query}</pre>
          </div>
          {generatedQuery.tables_used.length > 0 && (
            <div className="mt-2 text-xs text-blue-600">
              Tables: {generatedQuery.tables_used.join(', ')}
            </div>
          )}
        </div>
      )}
    </div>
  );
};

// Results Table Component
const ResultsTable = ({ result }) => {
  if (!result || result.error) return null;
  
  const { columns, rows, total_rows, truncated, execution_time_ms } = result.result || result;
  
  if (!columns || columns.length === 0) {
    return (
      <div className="p-8 text-center text-gray-500">
        <Icon name="info" className="text-4xl mb-4" />
        <p>Query executed successfully. No results returned.</p>
      </div>
    );
  }
  
  return (
    <div>
      <div className="flex items-center justify-between mb-4">
        <div className="flex items-center gap-4">
          <Badge variant="success">
            {total_rows} rows
          </Badge>
          {truncated && (
            <Badge variant="warning">Results truncated</Badge>
          )}
          <span className="text-sm text-gray-500">
            Execution time: {execution_time_ms}ms
          </span>
        </div>
        <Button variant="ghost" size="sm" icon="download">
          Export
        </Button>
      </div>
      
      <div className="overflow-auto max-h-96 border border-gray-200 rounded-lg">
        <table className="w-full text-sm">
          <thead className="bg-gray-50 sticky top-0">
            <tr>
              {columns.map((col, i) => (
                <th
                  key={i}
                  className="px-4 py-3 text-left font-medium text-gray-700 border-b border-gray-200"
                >
                  <div className="flex items-center gap-1">
                    <span>{col.name}</span>
                    <span className="text-xs text-gray-400">({col.data_type})</span>
                  </div>
                </th>
              ))}
            </tr>
          </thead>
          <tbody className="divide-y divide-gray-100">
            {rows.map((row, i) => (
              <tr key={i} className="hover:bg-gray-50">
                {columns.map((col, j) => (
                  <td key={j} className="px-4 py-2 text-gray-700">
                    {row[col.name] !== null && row[col.name] !== undefined
                      ? String(row[col.name])
                      : <span className="text-gray-400 italic">NULL</span>
                    }
                  </td>
                ))}
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
};

// Schema Browser Component
const SchemaBrowser = ({ connectionId, onTableSelect }) => {
  const [metadata, setMetadata] = useState(null);
  const [loading, setLoading] = useState(true);
  const [expandedTables, setExpandedTables] = useState(new Set());
  const [searchTerm, setSearchTerm] = useState('');
  
  useEffect(() => {
    loadMetadata();
  }, [connectionId]);
  
  const loadMetadata = async () => {
    setLoading(true);
    try {
      console.log(`[SchemaBrowser] Loading metadata for connection: ${connectionId}`);
      const data = await api.get(`/metadata/${connectionId}`);
      console.log(`[SchemaBrowser] Metadata loaded successfully:`, {
        totalTables: data.total_tables,
        totalColumns: data.total_columns,
        tables: data.tables?.map(t => ({ name: t.name, columns: t.columns?.length })) || []
      });
      setMetadata(data);
    } catch (error) {
      console.error('[SchemaBrowser] Failed to load metadata:', error);
    } finally {
      setLoading(false);
    }
  };
  
  const toggleTable = (tableName) => {
    setExpandedTables(prev => {
      const next = new Set(prev);
      if (next.has(tableName)) {
        next.delete(tableName);
      } else {
        next.add(tableName);
      }
      return next;
    });
  };
  
  const filteredTables = metadata?.tables?.filter(table =>
    table.name.toLowerCase().includes(searchTerm.toLowerCase()) ||
    table.columns.some(col => col.name.toLowerCase().includes(searchTerm.toLowerCase()))
  ) || [];
  
  if (loading) {
    return <Loading message="Loading schema..." />;
  }
  
  if (!metadata) {
    return (
      <div className="p-4 text-center text-gray-500">
        <Icon name="warning" className="text-2xl mb-2" />
        <p>Failed to load metadata</p>
        <p className="text-sm text-gray-400 mt-1">Check browser console for details</p>
        <Button onClick={loadMetadata} variant="ghost" size="sm" className="mt-3">
          Retry
        </Button>
      </div>
    );
  }
  
  if (metadata.total_tables === 0) {
    return (
      <div className="p-4 text-center text-gray-500 h-full flex flex-col items-center justify-center">
        <Icon name="database" className="text-4xl mb-2 text-gray-300" />
        <p className="font-medium">No tables found</p>
        <p className="text-sm text-gray-400 mt-2">The database connection is successful, but contains no tables.</p>
        <p className="text-xs text-gray-500 mt-3">
          {metadata.connection_type === 'sqlite' 
            ? 'For SQLite, make sure your database file contains tables.' 
            : 'Check your database credentials and permissions.'}
        </p>
        <Button onClick={loadMetadata} variant="ghost" size="sm" className="mt-4">
          Refresh
        </Button>
      </div>
    );
  }
  
  return (
    <div className="h-full flex flex-col">
      <div className="p-4 border-b border-gray-200">
        <div className="flex items-center justify-between mb-3">
          <div className="relative flex-1">
            <Icon name="search" className="absolute left-3 top-1/2 -translate-y-1/2 text-gray-400" />
            <input
              type="text"
              value={searchTerm}
              onChange={(e) => setSearchTerm(e.target.value)}
              placeholder="Search tables and columns..."
              className="w-full pl-10 pr-4 py-2 border border-gray-300 rounded-lg focus:ring-2 focus:ring-primary-500"
            />
          </div>
          <Button 
            size="sm" 
            variant="ghost" 
            icon="refresh" 
            onClick={loadMetadata}
            className="ml-2"
            title="Refresh metadata"
          />
        </div>
        <div className="mt-2 text-xs text-gray-500">
          {metadata.total_tables} tables • {metadata.total_columns} columns • {filteredTables.length} visible
        </div>
      </div>
      
      <div className="flex-1 overflow-auto p-2">
        {filteredTables.length === 0 && searchTerm && (
          <div className="p-4 text-center text-gray-500">
            <p>No tables or columns match "{searchTerm}"</p>
          </div>
        )}
        {filteredTables.map((table) => (
          <div key={table.full_name} className="mb-1">
            <button
              onClick={() => toggleTable(table.full_name)}
              className="w-full flex items-center gap-2 px-3 py-2 rounded-lg hover:bg-gray-100 text-left"
            >
              <Icon
                name={expandedTables.has(table.full_name) ? 'folder-open' : 'folder'}
                className="text-yellow-500"
              />
              <span className="font-medium text-gray-700">{table.name}</span>
              <span className="text-xs text-gray-400">({table.columns.length} cols)</span>
              {table.primary_keys.length > 0 && (
                <Icon name="key" className="text-yellow-500 text-xs" title="Has primary key" />
              )}
            </button>
            
            {expandedTables.has(table.full_name) && (
              <div className="ml-6 mt-1 space-y-0.5">
                {table.columns.map((col) => (
                  <div
                    key={col.name}
                    onClick={() => onTableSelect?.(table.name, col.name)}
                    className="flex items-center gap-2 px-3 py-1.5 rounded-lg hover:bg-gray-100 cursor-pointer text-sm"
                  >
                    <Icon name="column" className="text-gray-400 text-xs" />
                    <span className="text-gray-600">{col.name}</span>
                    <span className="text-xs text-gray-400">{col.original_type}</span>
                    {col.is_primary_key && (
                      <Icon name="key" className="text-yellow-500 text-xs" />
                    )}
                    {!col.nullable && (
                      <span className="text-xs text-red-400">NOT NULL</span>
                    )}
                  </div>
                ))}
              </div>
            )}
          </div>
        ))}
      </div>
    </div>
  );
};

// Main App Component
const App = () => {
  const [connections, setConnections] = useState([]);
  const [selectedConnection, setSelectedConnection] = useState(null);
  const [queryResult, setQueryResult] = useState(null);
  const [showConnectionModal, setShowConnectionModal] = useState(false);
  const [editingConnection, setEditingConnection] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);
  const [activeTab, setActiveTab] = useState('query'); // 'query', 'schema', 'history'
  
  useEffect(() => {
    loadConnections();
  }, []);
  
  const loadConnections = async () => {
    try {
      setLoading(true);
      const data = await api.get('/connections');
      setConnections(data.connections);
      
      // Auto-select first active connection
      if (data.connections.length > 0 && !selectedConnection) {
        const active = data.connections.find(c => c.status === 'active');
        setSelectedConnection(active || data.connections[0]);
      }
    } catch (error) {
      setError('Failed to load connections. Is the backend running?');
    } finally {
      setLoading(false);
    }
  };
  
  const handleCreateConnection = async (formData) => {
    try {
      await api.post('/connections', formData);
      setShowConnectionModal(false);
      loadConnections();
    } catch (error) {
      setError(error.message);
    }
  };
  
  const handleTestConnection = async (connectionId) => {
    try {
      const result = await api.post(`/connections/${connectionId}/test`);
      alert(result.success ? 'Connection successful!' : `Connection failed: ${result.message}`);
      loadConnections();
    } catch (error) {
      setError(error.message);
    }
  };
  
  const handleDeleteConnection = async (connectionId) => {
    if (!confirm('Are you sure you want to delete this connection?')) return;
    
    try {
      await api.delete(`/connections/${connectionId}`);
      if (selectedConnection?.id === connectionId) {
        setSelectedConnection(null);
      }
      loadConnections();
    } catch (error) {
      setError(error.message);
    }
  };
  
  const handleQueryResult = (result) => {
    setQueryResult(result);
  };
  
  if (loading) {
    return <Loading message="Loading DataSage Enterprise..." />;
  }
  
  return (
    <div className="min-h-screen bg-gray-50">
      {/* Header */}
      <header className="bg-white border-b border-gray-200 sticky top-0 z-40">
        <div className="px-6 py-4 flex items-center justify-between">
          <div className="flex items-center gap-3">
            <div className="w-10 h-10 gradient-bg rounded-lg flex items-center justify-center">
              <Icon name="database" className="text-white text-xl" />
            </div>
            <div>
              <h1 className="text-xl font-bold text-gray-800">DataSage Enterprise</h1>
              <p className="text-xs text-gray-500">AI-Powered Data Analysis Platform</p>
            </div>
          </div>
          
          <div className="flex items-center gap-4">
            <a
              href="http://localhost:8000/docs"
              target="_blank"
              className="text-sm text-gray-600 hover:text-primary-600 flex items-center gap-2"
            >
              <Icon name="code" />
              API Docs
            </a>
            <div className="w-px h-6 bg-gray-300"></div>
            <div className="flex items-center gap-2">
              <div className="w-2 h-2 bg-green-500 rounded-full animate-pulse"></div>
              <span className="text-sm text-gray-600">Backend Connected</span>
            </div>
          </div>
        </div>
      </header>
      
      {/* Main Content */}
      <div className="flex h-[calc(100vh-73px)]">
        {/* Sidebar */}
        <aside className="w-80 bg-white border-r border-gray-200 flex flex-col">
          <div className="p-4 border-b border-gray-200">
            <div className="flex items-center justify-between mb-3">
              <h2 className="font-semibold text-gray-700">Connections</h2>
              <Button
                size="sm"
                variant="ghost"
                icon="add"
                onClick={() => {
                  setEditingConnection(null);
                  setShowConnectionModal(true);
                }}
              >
                New
              </Button>
            </div>
            
            {connections.length === 0 ? (
              <div className="text-center py-6 text-gray-500">
                <Icon name="database" className="text-3xl mb-2" />
                <p className="text-sm">No connections yet</p>
                <Button
                  size="sm"
                  variant="primary"
                  className="mt-3"
                  onClick={() => setShowConnectionModal(true)}
                >
                  Add Connection
                </Button>
              </div>
            ) : (
              <div className="space-y-2">
                {connections.map((conn) => (
                  <div
                    key={conn.id}
                    onClick={() => setSelectedConnection(conn)}
                    className={`
                      p-3 rounded-lg cursor-pointer transition-all
                      ${selectedConnection?.id === conn.id
                        ? 'bg-primary-50 border border-primary-200'
                        : 'hover:bg-gray-50 border border-transparent'
                      }
                    `}
                  >
                    <div className="flex items-center justify-between">
                      <div className="flex items-center gap-2">
                        <Icon name="database" className="text-gray-400" />
                        <span className="font-medium text-gray-700">{conn.name}</span>
                      </div>
                      <div className={`w-2 h-2 rounded-full ${
                        conn.status === 'active' ? 'bg-green-500' :
                        conn.status === 'error' ? 'bg-red-500' :
                        'bg-gray-300'
                      }`}></div>
                    </div>
                    <div className="mt-1 flex items-center gap-2 text-xs text-gray-500">
                      <Badge variant="default">{conn.connection_type}</Badge>
                      <span>{conn.status}</span>
                    </div>
                  </div>
                ))}
              </div>
            )}
          </div>
          
          {selectedConnection && (
            <div className="p-4 border-b border-gray-200">
              <h3 className="text-sm font-medium text-gray-700 mb-2">Actions</h3>
              <div className="space-y-2">
                <Button
                  size="sm"
                  variant="ghost"
                  icon="refresh"
                  className="w-full justify-start"
                  onClick={() => handleTestConnection(selectedConnection.id)}
                >
                  Test Connection
                </Button>
                <Button
                  size="sm"
                  variant="ghost"
                  icon="edit"
                  className="w-full justify-start"
                  onClick={() => {
                    setEditingConnection(selectedConnection);
                    setShowConnectionModal(true);
                  }}
                >
                  Edit Connection
                </Button>
                <Button
                  size="sm"
                  variant="ghost"
                  icon="delete"
                  className="w-full justify-start text-red-600 hover:text-red-700 hover:bg-red-50"
                  onClick={() => handleDeleteConnection(selectedConnection.id)}
                >
                  Delete Connection
                </Button>
              </div>
            </div>
          )}
        </aside>
        
        {/* Main Panel */}
        <main className="flex-1 flex flex-col overflow-hidden">
          {error && (
            <Alert
              type="error"
              message={error}
              onClose={() => setError(null)}
            />
          )}
          
          {!selectedConnection ? (
            <div className="flex-1 flex items-center justify-center">
              <div className="text-center">
                <Icon name="database" className="text-6xl text-gray-300 mb-4" />
                <h2 className="text-xl font-semibold text-gray-700 mb-2">No Connection Selected</h2>
                <p className="text-gray-500 mb-4">Select a connection or create a new one to get started</p>
                <Button
                  onClick={() => setShowConnectionModal(true)}
                  icon="add"
                >
                  Create Connection
                </Button>
              </div>
            </div>
          ) : (
            <>
              {/* Tabs */}
              <div className="flex items-center gap-1 px-6 py-3 border-b border-gray-200 bg-white">
                <button
                  onClick={() => setActiveTab('query')}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    activeTab === 'query'
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Icon name="query" className="mr-2" />
                  Query
                </button>
                <button
                  onClick={() => setActiveTab('schema')}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    activeTab === 'schema'
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Icon name="table" className="mr-2" />
                  Schema
                </button>
                <button
                  onClick={() => setActiveTab('history')}
                  className={`px-4 py-2 rounded-lg font-medium transition-colors ${
                    activeTab === 'history'
                      ? 'bg-primary-100 text-primary-700'
                      : 'text-gray-600 hover:bg-gray-100'
                  }`}
                >
                  <Icon name="history" className="mr-2" />
                  History
                </button>
              </div>
              
              {/* Tab Content */}
              <div className="flex-1 overflow-auto p-6">
                {activeTab === 'query' && (
                  <div className="grid grid-cols-1 lg:grid-cols-3 gap-6 h-full">
                    <div className="lg:col-span-2 space-y-6">
                      <Card title="Query Editor">
                        <QueryEditor
                          connectionId={selectedConnection.id}
                          onResult={handleQueryResult}
                        />
                      </Card>
                      
                      {queryResult && (
                        <Card title="Results">
                          {queryResult.error ? (
                            <Alert type="error" message={queryResult.error} />
                          ) : (
                            <ResultsTable result={queryResult} />
                          )}
                        </Card>
                      )}
                    </div>
                    
                    <div className="lg:col-span-1">
                      <Card title="Schema Browser" className="h-full">
                        <SchemaBrowser
                          connectionId={selectedConnection.id}
                          onTableSelect={(table, column) => {
                            console.log('Selected:', table, column);
                          }}
                        />
                      </Card>
                    </div>
                  </div>
                )}
                
                {activeTab === 'schema' && (
                  <Card title="Database Schema" className="h-full">
                    <SchemaBrowser connectionId={selectedConnection.id} />
                  </Card>
                )}
                
                {activeTab === 'history' && (
                  <Card title="Query History">
                    <div className="text-center py-12 text-gray-500">
                      <Icon name="history" className="text-4xl mb-4" />
                      <p>Query history will be displayed here</p>
                    </div>
                  </Card>
                )}
              </div>
            </>
          )}
        </main>
      </div>
      
      {/* Connection Modal */}
      <Modal
        isOpen={showConnectionModal}
        onClose={() => setShowConnectionModal(false)}
        title={editingConnection ? 'Edit Connection' : 'New Connection'}
        size="lg"
      >
        <ConnectionForm
          connection={editingConnection}
          onSave={handleCreateConnection}
          onCancel={() => setShowConnectionModal(false)}
        />
      </Modal>
    </div>
  );
};

// Render the app
const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
