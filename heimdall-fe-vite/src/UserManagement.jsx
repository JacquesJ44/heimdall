import React, { useEffect, useState } from "react";
import axios from "./AxiosInstance"; // assuming you're using one
import { Link, useNavigate } from "react-router-dom";
import { jwtDecode } from "jwt-decode";
import { Plus } from "lucide-react";

const ROLES = ["client", "admin", "superadmin"];

const UserManagement = () => {
  const [users, setUsers] = useState([]);
  const navigate = useNavigate();
  const currentUserId = jwtDecode(localStorage.getItem("token")).sub;

  useEffect(() => {
    axios.get("/api/register/users").then((res) => setUsers(res.data));
  }, []);

  const handleRoleChange = async (user, role) => {
    if (!window.confirm(`Change the role of ${user.name} ${user.surname} from ${user.role} to ${role}?`)) {
      return;
    }

    try {
      await axios.put(`/api/register/users/${user.id}/role`, { role });
      setUsers((prev) => prev.map((u) => (u.id === user.id ? { ...u, role } : u)));
    } catch (error) {
      alert(error.response?.data?.msg || "Could not change the role.");
    }
  };

  const handleActiveChange = async (user, isActive) => {
    if (!isActive && !window.confirm(`Deactivate ${user.name} ${user.surname}? They will no longer be able to log in.`)) {
      return;
    }

    try {
      await axios.put(`/api/register/users/${user.id}/active`, { is_active: isActive });
      setUsers((prev) => prev.map((u) => (u.id === user.id ? { ...u, is_active: isActive ? 1 : 0 } : u)));
    } catch (error) {
      alert(error.response?.data?.msg || "Could not update the user.");
    }
  };

  return (
    <div className="p-3 sm:p-6 w-full">
      <div className="flex flex-wrap justify-between items-center gap-4 mb-4">
        <h1 className="text-2xl font-semibold">User Management</h1>
        <Link to="/register" className="btn btn-accent">
          <Plus size={18} /> Add New User
        </Link>
      </div>
      <div className="overflow-x-auto">
      <table className="table w-full">
        <thead>
          <tr>
            <th>Name</th>
            <th>Email</th>
            <th>Role</th>
            <th>Active</th>
            <th>Assign Sites</th>
          </tr>
        </thead>
        <tbody>
          {users.map((u) => (
            <tr key={u.id}>
              <td>{u.name} {u.surname}</td>
              <td>{u.email}</td>
              <td>
                <select
                  className="select select-bordered select-sm w-36"
                  value={u.role}
                  disabled={String(u.id) === currentUserId}
                  title={String(u.id) === currentUserId ? "You cannot change your own role" : undefined}
                  onChange={(e) => handleRoleChange(u, e.target.value)}
                  aria-label={`Role for ${u.name} ${u.surname}`}
                >
                  {ROLES.map((role) => (
                    <option key={role} value={role}>{role}</option>
                  ))}
                </select>
              </td>
              <td>
                <input
                  type="checkbox"
                  className="checkbox checkbox-accent"
                  checked={u.is_active !== 0}
                  disabled={String(u.id) === currentUserId}
                  title={String(u.id) === currentUserId ? "You cannot deactivate your own account" : undefined}
                  onChange={(e) => handleActiveChange(u, e.target.checked)}
                  aria-label={`${u.name} ${u.surname} is active`}
                />
              </td>
              <td>
                {u.role === "client" ? (
                  <button
                    className="btn btn-sm btn-accent"
                    onClick={() => navigate(`/register/users/${u.id}/sites`)}
                  >
                    Assign Sites
                  </button>
                ) : (
                  <span className="text-gray-400 italic">N/A</span>
                )}
              </td>
            </tr>
          ))}
        </tbody>
      </table>
      </div>
    </div>
  );
};

export default UserManagement;
