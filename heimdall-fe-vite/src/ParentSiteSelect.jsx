import { useEffect, useState } from "react";
import axios from './AxiosInstance'

const ParentSiteSelect = ({ value, onChange, siteId }) => {
    const [sites, setSites] = useState([]);

    useEffect(() => {
        axios.get('/api/sites')
          .then(response => setSites(response.data))
          .catch(error => console.error('Error fetching sites:', error));
      }, []);

    // Only one level of nesting is allowed
    const hasChildren = sites.some(site => site.parent_id === siteId);
    const options = sites.filter(site => site.parent_id === null && site.id !== siteId);

    return (
        <div className="form-control mt-2">
            <label className="label" htmlFor="parent-site">
                <span className="label-text">Parent Site</span>
            </label>
            <select
                id="parent-site"
                className="select select-bordered w-full"
                value={value}
                onChange={(e) => onChange(e.target.value)}
                disabled={hasChildren}
            >
                <option value="">None</option>
                {options.map(site => (
                    <option key={site.id} value={site.id}>{site.name}</option>
                ))}
            </select>
            {hasChildren && (
                <p className="mt-1 text-xs text-gray-500">This site has child sites, so it cannot have a parent.</p>
            )}
        </div>
    );
}

export default ParentSiteSelect;
