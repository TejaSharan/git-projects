const { useState, useEffect } = React;

const API_URL = 'http://localhost:8000/items';

function App() {
  const [items, setItems] = useState([]);
  const [loading, setLoading] = useState(true);
  const [search, setSearch] = useState('');
  const [isModalOpen, setIsModalOpen] = useState(false);
  const [editingItem, setEditingItem] = useState(null);
  const [isAdmin, setIsAdmin] = useState(false);
  const [adminToken, setAdminToken] = useState('');

  // Form State
  const [formData, setFormData] = useState({
    APPCODE: '',
    Environment: 'NA',
    HOSTNAME: 'NA',
    IP_ADDRESS: 'NA',
    DB_TYPE: 'NA',
    APP_OWNER: 'NA',
    POC: 'NA',
    STATUS: 'Active'
  });

  useEffect(() => {
    fetchItems();
  }, [search]);

  const fetchItems = async () => {
    setLoading(true);
    console.log("tejjjjjaa")
    try {
      const url = search ? `${API_URL}?search=${encodeURIComponent(search)}` : API_URL;
      const response = await fetch(url);
      const data = await response.json();
      setItems(data);
    } catch (error) {
      console.error('Error fetching items:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDelete = async (id) => {
    if (!confirm('Are you sure you want to delete this item?')) return;
    try {
      await fetch(`${API_URL}/${id}`, { 
        method: 'DELETE',
        headers: { 'x-admin-token': adminToken }
      });
      fetchItems();
    } catch (error) {
      console.error('Error deleting item:', error);
    }
  };

  const handleOpenModal = (item = null) => {
    if (item) {
      setEditingItem(item);
      setFormData({
        APPCODE: item.APPCODE,
        Environment: item.Environment,
        HOSTNAME: item.HOSTNAME,
        IP_ADDRESS: item.IP_ADDRESS,
        DB_TYPE: item.DB_TYPE || 'NA',
        APP_OWNER: item.APP_OWNER || 'NA',
        POC: item.POC || 'NA',
        STATUS: item.STATUS
      });
    } else {
      setEditingItem(null);
      setFormData({
        APPCODE: '',
        Environment: 'NA',
        HOSTNAME: 'NA',
        IP_ADDRESS: 'NA',
        DB_TYPE: 'NA',
        APP_OWNER: 'NA',
        POC: 'NA',
        STATUS: 'Active'
      });
    }
    setIsModalOpen(true);
  };

  const handleCloseModal = () => {
    setIsModalOpen(false);
    setEditingItem(null);
  };

  const handleSubmit = async (e) => {

    console.log("tejjjjjaa")
    e.preventDefault();
    try {
      if (editingItem) {
        await fetch(`${API_URL}/${editingItem.id}`, {
          method: 'PUT',
          headers: { 
            'Content-Type': 'application/json',
            'x-admin-token': adminToken
          },
          body: JSON.stringify(formData)
        });
      } else {
        await fetch(API_URL, {
          method: 'POST',
          headers: { 
            'Content-Type': 'application/json',
            'x-admin-token': adminToken
          },
          body: JSON.stringify(formData)
        });
      }
      handleCloseModal();
      fetchItems();
    } catch (error) {
      console.error('Error saving item:', error);
    }
  };

  const handleAdminLogin = () => {
    if (isAdmin) {
      setIsAdmin(false);
      setAdminToken('');
      return;
    }
    const password = prompt('Enter Admin Password:');
    if (password === 'admin123') {
      setIsAdmin(true);
      setAdminToken(password);
    } else if (password) {
      alert('Incorrect password!');
    }
  };

  return (
    <div className="dashboard-container">
      <header className="header" style={{ display: 'flex', justifyContent: 'space-between', alignItems: 'center' }}>
        <div className="header-brand">
          <img src="logo/bank.webp" alt="Bank Logo" className="brand-logo" />
          <h1>InvenStore Dashboard</h1>
        </div>
        <button className="btn btn-outline" onClick={handleAdminLogin}>
          {isAdmin ? 'Logout Admin' : 'Admin Login'}
        </button>
      </header>

      <div className="controls-bar">
        <input
          type="text"
          className="search-input"
          placeholder="Search all columns..."
          value={search}
          onChange={(e) => setSearch(e.target.value)}
        />
        {isAdmin && (
          <button className="btn btn-primary" onClick={() => handleOpenModal()}>
            <svg width="20" height="20" viewBox="0 0 24 24" fill="none" stroke="currentColor" strokeWidth="2" strokeLinecap="round" strokeLinejoin="round">
              <line x1="12" y1="5" x2="12" y2="19"></line>
              <line x1="5" y1="12" x2="19" y2="12"></line>
            </svg>
            Add New Item
          </button>
        )}
      </div>

      {loading ? (
        <div className="loader-container">
          <div className="loader"></div>
        </div>
      ) : items.length === 0 ? (
        <div className="empty-state">
          <h3>No items found</h3>
          <p>{search ? 'Try adjusting your search query' : 'Get started by adding a new inventory item'}</p>
        </div>
      ) : (
        <div className="table-container">
          <table className="excel-table">
            <thead>
              <tr>
                <th>App Code</th>
                <th>Environment</th>
                <th>Hostname</th>
                <th>IP Address</th>
                <th>DB Type</th>
                <th>App Owner</th>
                <th>POC</th>
                <th>Status</th>
                {isAdmin && <th>Actions</th>}
              </tr>
            </thead>
            <tbody>
              {items.map(item => (
                <tr key={item.id}>
                  <td className="font-semibold">{item.APPCODE}</td>
                  <td>{item.Environment}</td>
                  <td>{item.HOSTNAME}</td>
                  <td>{item.IP_ADDRESS}</td>
                  <td>{item.DB_TYPE}</td>
                  <td>{item.APP_OWNER}</td>
                  <td>{item.POC}</td>
                  <td>
                    <span className={`status-badge status-${item.STATUS.toLowerCase()}`}>
                      {item.STATUS}
                    </span>
                  </td>
                  {isAdmin && (
                    <td className="actions-cell">
                      <button className="btn btn-sm btn-outline" onClick={() => handleOpenModal(item)}>Edit</button>
                      <button className="btn btn-sm btn-danger" onClick={() => handleDelete(item.id)}>Delete</button>
                    </td>
                  )}
                </tr>
              ))}
            </tbody>
          </table>
        </div>
      )}

      {isModalOpen && (
        <div className="modal-overlay">
          <div className="modal-content">
            <div className="modal-header">
              <h2 className="modal-title">{editingItem ? 'Edit Item' : 'Add New Item'}</h2>
              <button className="close-btn" onClick={handleCloseModal}>&times;</button>
            </div>

            <form onSubmit={handleSubmit}>
              <div className="form-grid">
                <div className="form-group">
                  <label className="form-label">App Code</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.APPCODE}
                    onChange={(e) => setFormData({ ...formData, APPCODE: e.target.value })}
                    required
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Environment</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.Environment}
                    onChange={(e) => setFormData({ ...formData, Environment: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Hostname</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.HOSTNAME}
                    onChange={(e) => setFormData({ ...formData, HOSTNAME: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">IP Address</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.IP_ADDRESS}
                    onChange={(e) => setFormData({ ...formData, IP_ADDRESS: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">DB Type</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.DB_TYPE}
                    onChange={(e) => setFormData({ ...formData, DB_TYPE: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">App Owner</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.APP_OWNER}
                    onChange={(e) => setFormData({ ...formData, APP_OWNER: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">POC</label>
                  <input
                    type="text"
                    className="form-input"
                    value={formData.POC}
                    onChange={(e) => setFormData({ ...formData, POC: e.target.value })}
                  />
                </div>

                <div className="form-group">
                  <label className="form-label">Status</label>
                  <select
                    className="form-select"
                    value={formData.STATUS}
                    onChange={(e) => setFormData({ ...formData, STATUS: e.target.value })}
                  >
                    <option value="Active">Active</option>
                    <option value="Inactive">Inactive</option>
                    <option value="NA">NA</option>
                  </select>
                </div>
              </div>

              <div className="modal-footer">
                <button type="button" className="btn btn-outline" onClick={handleCloseModal}>
                  Cancel
                </button>
                <button type="submit" className="btn btn-primary">
                  {editingItem ? 'Save Changes' : 'Add Item'}
                </button>
              </div>
            </form>
          </div>
        </div>
      )}
    </div>
  );
}

const root = ReactDOM.createRoot(document.getElementById('root'));
root.render(<App />);
