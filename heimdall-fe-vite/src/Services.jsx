import { useEffect, useState, Fragment } from "react";
import { Link } from "react-router-dom";
import axios from './AxiosInstance';
import { CheckCircle, XCircle, PauseCircle, Plus, Clock, Star, Pencil, Trash2 } from "lucide-react";

const Services = () => {
    
    const [services, setServices] = useState([]);
    
    const [showSuccess, setShowSuccess] = useState(false);
    const [showModal, setShowModal] = useState(false);
    const [serviceToDelete, setServiceToDelete] = useState(null);

    const [searchQuery, setSearchQuery] = useState('');

    useEffect(() => {
        axios.get('/api/services')
          .then(response => {
            setServices(response.data);
          })
          .catch(error => {
            console.error('Error fetching data:', error);
          });
      }, []);
    
    const [expandedRow, setExpandedRow] = useState(null);
    const toggleRow = (index) => {
    setExpandedRow(expandedRow === index ? null : index);
    };
    
    const searchableFields = ['site_name', 'unit_number', 'gpon_serial', 'onu_number', 'customer_fullname', 'email'];
    const filteredServices = services.filter(service =>
        searchableFields.some(field =>
          (service[field] || '').toLowerCase().includes(searchQuery.toLowerCase())
        )
      );

    const handleDelete = async (serviceId) => {
        setShowModal(false);

        try {
            // Make the DELETE request to Flask, including site ID
            await axios.delete('/api/services/deleteservice', {
            data: { id: serviceId }, // sending ?id=123
      });
          // Show success message
          setShowSuccess(true);

          // Remove the deleted site from the list without reloading
          setServices((prevServices) => prevServices.filter(services => services.id !== serviceId));

          // Wait 1.5 seconds before reloading
          setTimeout(() => {
          setShowSuccess(false);
          }, 1500);
        } catch (err) {
          console.error('Could not delete site', err);
          alert('Could not delete site.');
        }
      };

    return ( 
        <div className="min-h-screen bg-base-100 p-2 sm:p-4">
            <div className="card w-full shadow-2xl bg-base-200 p-3 sm:p-6">

                <div className="flex flex-col sm:flex-row sm:justify-between sm:items-start mb-5 gap-4">
                    <div className="w-full sm:max-w-xs">
                        {/* Search Bar with Clear Button */}
                        <div className="relative">
                            <input
                            type="text"
                            placeholder="Search services..."
                            className="input input-bordered w-full pr-10"
                            value={searchQuery}
                            onChange={(e) => setSearchQuery(e.target.value)}
                            aria-describedby="service-search-help"
                            />
                            {searchQuery && (
                            <button
                                onClick={() => setSearchQuery('')}
                                className="absolute right-2 top-1/2 transform -translate-y-1/2 text-gray-500 hover:text-gray-800"
                            >
                                ✕
                            </button>
                            )}
                        </div>
                        <p id="service-search-help" className="mt-1 text-xs text-gray-500">
                            Search by site, unit number, GPON serial, ONU number, customer name or email
                        </p>
                    </div>

                    {/* Add New Service Button */}
                    <Link to="/services/addservice" className="btn btn-accent w-full sm:w-auto">
                        <Plus size={18} /> Add New Service
                    </Link>
                </div>
                
                <div className="overflow-x-auto">
<table className="table w-full text-sm">
                    <thead>
                        <tr>
                            <th>Site</th> 
                            <th>Unit Number</th>
                            <th>GPON Serial</th>
                            <th>ONU Number</th>
                            <th>Customer Full Name</th>
                            {/* <th>Debit Order Status</th> */}
                            <th>Status</th>
                            <th>Package</th>
                            <th>Details</th>
                            <th>More Actions</th>
                        </tr>
                    </thead> 
                    <tbody>
                    {filteredServices && filteredServices.map((service, index) => (
                        <Fragment key={service.id}>
                            <tr className="hover">
                            <td>{service.site_name}</td>
                            <td>{service.unit_number}</td>
                            <td>{service.gpon_serial}</td>
                            <td>{service.onu_number}</td>
                            <td>{service.customer_fullname}</td>
                            {/* <td>{service.debit_order_status}</td> */}
                            <td>
                                <span
                                    className={`inline-flex items-center gap-2 px-3 py-1 rounded-full text-sm font-semibold border ${
                                    service.status === "Active"
                                        ? "text-green-600 border-green-600 bg-green-50"
                                        : service.status === "Inactive"
                                        ? "text-red-600 border-red-600 bg-red-50"
                                        : service.status === "Suspended"
                                        ? "text-blue-600 border-blue-600 bg-blue-50"
                                        : service.status === "Cancelling"
                                        ? "text-orange-600 border-orange-600 bg-orange-50"
                                        : service.status === "Exempt"
                                        ? "text-purple-600 border-purple-600 bg-purple-50"
                                        : "text-slate-500 border-slate-400 bg-slate-100"
                                    }`}
                                >
                                    {service.status === "Active" && (
                                    <>
                                        <CheckCircle className="w-4 h-4" />
                                        Active
                                    </>
                                    )}
                                    {service.status === "Inactive" && (
                                    <>
                                        <XCircle className="w-4 h-4" />
                                        Inactive
                                    </>
                                    )}
                                    {service.status === "Suspended" && (
                                    <>
                                        <PauseCircle className="w-4 h-4" />
                                        Suspended
                                    </>
                                    )}
                                    {service.status === "Cancelling" && (
                                    <>
                                        <Clock className="w-4 h-4" />
                                        Cancelling
                                    </>
                                    )}
                                    {service.status === "Exempt" && (
                                    <>
                                        <Star className="w-4 h-4" />
                                        Exempt
                                    </>
                                    )}
                                </span>
                            </td>
                            <td>{service.product_name}</td>
                            <td>
                                <button
                                className="btn btn-sm btn-outline"
                                onClick={() => toggleRow(index)}
                                >
                                {expandedRow === index ? "Hide" : "Details"}
                                </button>
                            </td>

                            <td>
                                <div className="flex gap-1">
                                    <Link to={'/services/editservice/' + service.id} className="btn btn-sm btn-square btn-ghost" title="Edit" aria-label="Edit">
                                        <Pencil size={16} />
                                    </Link>
                                    <button onClick={() => { setShowModal(true); setServiceToDelete(service.id) }} className="btn btn-sm btn-square btn-ghost text-error" title="Delete" aria-label="Delete">
                                        <Trash2 size={16} />
                                    </button>
                                </div>
                            </td>  

                            
                            </tr>
                                {expandedRow === index && (
                                <tr>
                                    <td colSpan="100%">
                                    <div className="bg-white dark:bg-gray-900 p-4 rounded text-right">
                                        <p><strong>Site:</strong> {service.site_name}</p>
                                        <p><strong>Unit Number:</strong> {service.unit_number}</p>
                                        <p><strong>Name:</strong> {service.customer_fullname}</p>
                                        <p><strong>Contact Number:</strong> {service.contact_number}</p>
                                        <p><strong>Email:</strong> {service.email}</p>
                                        <p>---------------</p>
                                        <p><strong>ONU Make:</strong> {service.onu_make}</p>
                                        <p><strong>ONU Model:</strong> {service.onu_model}</p>
                                        <p><strong>ONU Serial:</strong> {service.onu_serial}</p>
                                        <p><strong>Light Level:</strong> {service.light_level}</p>
                                        <p><strong>PPPoE Username:</strong> {service.pppoe_un}</p>
                                        <p><strong>PPPoE Password:</strong> {service.pppoe_pw}</p>
                                        <p>---------------</p>
                                        <p><strong>2.4GHz SSID:</strong> {service.ssid_24ghz}</p>
                                        <p><strong>2.4GHz Password:</strong> {service.password_24ghz}</p>
                                        <p><strong>5GHz SSID:</strong> {service.ssid_5ghz}</p>
                                        <p><strong>5GHz Password:</strong> {service.password_5ghz}</p>
                                        <p>---------------</p>
                                        <p><strong>Fluent Living:</strong> {service.fluent_living ? "Yes" : "No"}</p>
                                        <p><strong>Debit Order Status:</strong> {service.debit_order_status}</p>
                                        <p><strong>Activation Date:</strong> {service.activation_date ?
                                                                                    new Date(service.activation_date).toLocaleDateString('en-GB', { day: '2-digit', month: 'short', year: 'numeric' }) 
                                                                                : 'N/A'}</p>
                                        <p><strong>Comments:</strong> {service.comments}</p>
                                    </div>
                                    </td>
                                </tr>
                            )}
                        </Fragment>
                    ))}
                    </tbody>
                </table>
</div>

                {/* Modal */}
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
                            onClick={() => handleDelete(serviceToDelete)}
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
                    ✅ Service deleted successfully!
                    </div>
                )}
            </div>
        </div>
     );
}
 
export default Services;