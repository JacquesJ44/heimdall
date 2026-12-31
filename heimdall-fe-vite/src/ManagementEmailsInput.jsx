const ManagementEmailsInput = ({ value, onChange }) => (
    <div className="form-control mt-2">
        <label className="label">
            <span className="label-text">Management Emails</span>
        </label>
        <textarea className="textarea textarea-bordered w-full"
            placeholder="manager@example.com, owner@example.com"
            value={ value }
            onChange={(e) => onChange(e.target.value)}
            />
        <p className="text-xs text-base-content/60 mt-1">
            Optional. Separate addresses with commas. They receive a copy of this site's bulk emails.
        </p>
    </div>
);

export default ManagementEmailsInput;
