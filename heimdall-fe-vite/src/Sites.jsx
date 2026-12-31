import { useEffect, useState } from "react";
import { Link } from "react-router-dom";
import { Plus, Pencil, Trash2, Mail, ChevronDown, ChevronRight } from "lucide-react";
import axios from './AxiosInstance';
import TreeLine from './TreeLine';

const Sites = () => {

    const [sites, setSites] = useState(null);

    const [showSuccess, setShowSuccess] = useState(false);
    const [showModal, setShowModal] = useState(false);
    const [siteToDelete, setSiteToDelete] = useState(null);

    useEffect(() => {
        axios.get('/api/sites')
          .then(response => {
            setSites(response.data);
            // console.log(response.data);
          })
          .catch(error => {
            console.error('Error fetching data:', error);
          });
      }, []);

    const handleDelete = async (siteId) => {
        setShowModal(false);

        try {
            // Make the DELETE request to Flask, including site ID
            await axios.delete('/api/sites/deletesite', {
            data: { id: siteId }, // sending ?id=123
      });
          // Show success message
          setShowSuccess(true);

          // Remove the deleted site from the list without reloading
          setSites((prevSites) => prevSites.filter(site => site.id !== siteId));

          // Wait 1.5 seconds before reloading
          setTimeout(() => {
          setShowSuccess(false);
          }, 1500);
        } catch (err) {
          console.error('Could not delete site', err);
          alert(err.response?.data?.error || 'Cannot delete - Live service using this site');
        }
      };

    const [collapsed, setCollapsed] = useState([]);
    const toggleSite = (siteId) => {
        setCollapsed(prev => prev.includes(siteId) ? prev.filter(id => id !== siteId) : [...prev, siteId]);
    };

    const childrenOf = (siteId) => (sites || []).filter(site => site.parent_id === siteId);

    // Each parent is followed by its children unless it has been collapsed
    const rows = childrenOf(null).flatMap(site => [
        site,
        ...(collapsed.includes(site.id) ? [] : childrenOf(site.id)),
    ]);

    return ( 
        <div className="min-h-screen bg-base-100 p-2 sm:p-4">
            <div className="card w-full shadow-2xl bg-base-200 p-3 sm:p-6">
                    <div className="flex justify-end max-w mb-5">
                        <Link to='/sites/addsite' className="btn btn-accent">
                            <Plus size={18} /> Add New Site
                        </Link>
                    </div>
                    <div className="overflow-x-auto">
<table className="table table-full text-sm">
                        <thead>
                            <tr>
                                <th>Name</th> 
                                <th>Street</th> 
                                <th>Suburb</th>
                                <th>Running Cost</th> 
                                <th>Management Emails</th>
                                <th>More Actions</th>
                            </tr>
                        </thead> 
                        <tbody>
                            {rows.map((site) => (
                                <tr key={site.id} className={site.parent_id ? 'text-xs text-base-content/60' : ''}>
                                    <td className="relative">
                                        {site.parent_id && <TreeLine className="left-7" />}
                                        <div className={`flex items-center gap-1 ${site.parent_id ? 'pl-10' : ''}`}>
                                            {!site.parent_id && (childrenOf(site.id).length > 0 ? (
                                                <button
                                                    className="btn btn-xs btn-square btn-ghost"
                                                    onClick={() => toggleSite(site.id)}
                                                    aria-expanded={!collapsed.includes(site.id)}
                                                    aria-label={`Show or hide child sites of ${site.name}`}
                                                >
                                                    {collapsed.includes(site.id) ? <ChevronRight size={16} /> : <ChevronDown size={16} />}
                                                </button>
                                            ) : (
                                                <span className="w-6 shrink-0" />
                                            ))}
                                            <span className={site.parent_id ? '' : 'font-semibold'}>{site.name}</span>
                                        </div>
                                    </td>
                                    <td>{site.street}</td>
                                    <td>{site.suburb}</td>
                                    <td>R{site.running_cost}</td>
                                    <td>
                                        {site.management_emails?.split(', ').map(email => <div key={email}>{email}</div>)}
                                    </td>
                                    <td>
                                        <div className="flex gap-1">
                                            <Link to={'/sites/editsite/' + site.id} className="btn btn-sm btn-square btn-ghost" title="Edit" aria-label="Edit">
                                                <Pencil size={16} />
                                            </Link>
                                            <button onClick={() => { setShowModal(true); setSiteToDelete(site.id) }} className="btn btn-sm btn-square btn-ghost text-error" title="Delete" aria-label="Delete">
                                                <Trash2 size={16} />
                                            </button>
                                            <Link to={'/sites/bulkemail'} className="btn btn-sm btn-square btn-ghost" title="Send Bulk Email" aria-label="Send Bulk Email">
                                                <Mail size={16} />
                                            </Link>
                                        </div>
                                    </td>    
                                </tr>
                            ))}
                        </tbody>
                    </table>
</div>
                    {showModal && (
                    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black bg-opacity-40">
                        <div className="bg-white dark:bg-gray-900 p-6 rounded-lg shadow-lg mx-4">
                            <h3 className="text-lg font-semibold mb-4">Are you sure?</h3>
                            <div className="flex justify-end gap-4">
                            <button
                                onClick={() => setShowModal(false)}
                                className="btn btn-accent"
                            >
                                Cancel
                            </button>
                            <button
                                onClick={() => handleDelete(siteToDelete)}
                                className="btn btn-warning"
                            >
                                Yes, delete it
                            </button>
                            </div>
                        </div>
                    </div>
                    )}
                    {showSuccess && (
                        <div className="fixed top-6 left-1/2 transform -translate-x-1/2 max-w-[90vw] bg-green-100 text-green-800 border border-green-300 rounded px-6 py-3 shadow-lg z-50">
                        ✅ Site deleted successfully!
                        </div>
                    )}
            </div>
                
        </div>
    );
};
 
export default Sites;