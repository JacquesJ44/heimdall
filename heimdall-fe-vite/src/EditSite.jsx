import { useState, useEffect } from "react";
import { useNavigate, useParams } from "react-router-dom";
import axios from './AxiosInstance'
import ParentSiteSelect from './ParentSiteSelect'
import ManagementEmailsInput from './ManagementEmailsInput'

const EditSite = () => {

    const { id } = useParams();

    const [name, setName] = useState('');
    const [street, setStreet] = useState('');
    const [suburb, setSuburb] = useState('');
    const [running_cost, setRunningCost] = useState('');
    const [parent_id, setParentId] = useState('');
    const [management_emails, setManagementEmails] = useState('');

    const [showSuccess, setShowSuccess] = useState(false)
    
    let navigate = useNavigate()

    useEffect(() => {
        axios.get(`/api/sites/editsite/${id}`)
          .then(response => {
            const data = response.data;
            // console.log(data);
            setName(data.name);
            setStreet(data.street);
            setSuburb(data.suburb);
            setRunningCost(data.running_cost);
            setParentId(data.parent_id ?? '');
            setManagementEmails(data.management_emails ?? '');
          })
          .catch(error => {
            console.error('Error fetching data:', error);
          });
      }, [id]);

    const handleSubmit = async e => {
        e.preventDefault();
        try {
          const response = await axios.put(`/api/sites/editsite/${id}`, { name, street, suburb, running_cost, parent_id, management_emails });
        //   console.log('RESPONSE:', response);
          setShowSuccess(true);
          // Wait 1.5 seconds before reloading
          setTimeout(() => {
          navigate('/sites');
            }, 1500);
        } catch (error) {
          alert(error.response.data.msg || error.response.data.error);
        }
      };

    return (          
        <div className="w-full flex items-center justify-center py-6">
            <div className="card flex-shrink-0 w-full max-w-sm shadow-2xl bg-base-200">
                <div className="card-body">
                    <form onSubmit={handleSubmit}>
                        <div className="form-control mt-2">
                            <label className="label">
                                <span className="label-text">Name</span>    
                            </label>
                            <input className="input input-bordered w-full"
                                type="text" 
                                // placeholder="Name"  
                                required
                                value = { name }
                                onChange={(e) => setName(e.target.value)}
                                />
                        </div>

                        <div className="form-control mt-2">
                            <label className="label">
                                <span className="label-text">Street</span>    
                            </label>
                            <input className="input input-bordered w-full"
                                type="text" 
                                // placeholder="Street"  
                                required
                                value = { street }
                                onChange={(e) => setStreet(e.target.value)}
                                />
                        </div>

                        <div className="form-control mt-2">
                            <label className="label">
                                <span className="label-text">Suburb</span>    
                            </label>
                            <input className="input input-bordered w-full"
                                type="text" 
                                // placeholder="Suburb"  
                                required
                                value = { suburb }
                                onChange={(e) => setSuburb(e.target.value)}
                                />
                        </div>

                        <div className="form-control mt-2">
                            <label className="label">
                                <span className="label-text">Running Cost</span>    
                            </label>
                            <input className="input input-bordered w-full"
                                type="text" 
                                // placeholder="Suburb"  
                                required
                                value = { running_cost }
                                onChange={(e) => setRunningCost(e.target.value)}
                                />
                        </div>

                        <ParentSiteSelect value={parent_id} onChange={setParentId} siteId={Number(id)} />

                                                <ManagementEmailsInput value={management_emails} onChange={setManagementEmails} />

                        <div className="form-control mt-6">
                            <button className="btn btn-accent">Update</button>
                        </div>
                    </form>
                    {showSuccess && (
                                <div className="fixed top-6 left-1/2 transform -translate-x-1/2 max-w-[90vw] bg-green-100 text-green-800 border border-green-300 rounded px-6 py-3 shadow-lg z-50">
                                ✅ Site edited succesfully!
                                </div>
                            )}               
                </div>
            </div>  
        </div>        
    );
}
 
export default EditSite;