import { useQuery } from "@tanstack/react-query";
import { useTranslation } from "react-i18next";
import { fetchClinics } from "../api/clinics"; 

/**
 * Modern Admin Dashboard for managing clinic submissions and test types.
 * Features a sidebar layout and a queue for pending submissions.
 */
export default function AdminDashboard() {
  const { t } = useTranslation();

  // We query for clinics with a 'pending' status to populate our queue.
  const { data: submissions = [], isLoading } = useQuery({
    queryKey: ["admin-submissions"],
    queryFn: () => fetchClinics({ status: "pending" }), 
  });

  const list = Array.isArray(submissions) ? submissions : (submissions.results ?? []);

  return (
    <div className="min-h-screen bg-gray-50 flex">
      {/* Sidebar Navigation */}
      <aside className="w-64 bg-white border-r border-gray-200 hidden md:flex flex-col">
        <div className="p-6 border-b border-gray-100">
          <h2 className="text-xl font-bold text-blue-700 tracking-tight">QHF Admin</h2>
        </div>
        <nav className="flex-1 p-4 space-y-1">
          <button className="w-full text-left px-4 py-2.5 text-sm font-semibold bg-blue-50 text-blue-700 rounded-xl transition">
            Submissions
          </button>
          <button className="w-full text-left px-4 py-2.5 text-sm font-medium text-gray-600 hover:bg-gray-50 rounded-xl transition">
            Verified Clinics
          </button>
          <button className="w-full text-left px-4 py-2.5 text-sm font-medium text-gray-600 hover:bg-gray-50 rounded-xl transition">
            Test Inventory
          </button>
        </nav>
        <div className="p-4 border-t border-gray-100 text-xs text-gray-400">
          v1.0.4 &copy; 2024
        </div>
      </aside>

      {/* Main Content Area */}
      <main className="flex-1 p-8">
        <div className="max-w-6xl mx-auto">
          <header className="mb-8 flex justify-between items-end">
            <div>
              <h1 className="text-2xl font-bold text-gray-900">Submission Queue</h1>
              <p className="text-gray-500 text-sm">Review and approve user-submitted clinics.</p>
            </div>
            <div className="flex gap-4">
              <div className="bg-white px-6 py-4 rounded-2xl shadow-sm border border-gray-100 text-center">
                <p className="text-xs font-bold text-gray-400 uppercase tracking-widest">Pending</p>
                <p className="text-2xl font-black text-blue-600">{list.length}</p>
              </div>
            </div>
          </header>

          {isLoading ? (
            <div className="animate-pulse space-y-4">
              <div className="h-12 bg-gray-200 rounded-xl w-full"></div>
              <div className="h-40 bg-gray-200 rounded-xl w-full"></div>
            </div>
          ) : (
            <div className="bg-white rounded-3xl shadow-sm border border-gray-100 overflow-hidden">
              <table className="w-full text-left">
                <thead className="bg-gray-50/50 border-b border-gray-100">
                  <tr>
                    <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-wider">Clinic Details</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-wider">Location</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-wider">Source</th>
                    <th className="px-6 py-4 text-[10px] font-bold text-gray-400 uppercase tracking-wider text-right">Actions</th>
                  </tr>
                </thead>
                <tbody className="divide-y divide-gray-50">
                  {list.length === 0 ? (
                    <tr>
                      <td colSpan="4" className="px-6 py-12 text-center text-gray-400 italic">No submissions awaiting review.</td>
                    </tr>
                  ) : (
                    list.map((sub) => (
                      <tr key={sub.id} className="hover:bg-blue-50/30 transition-colors">
                        <td className="px-6 py-5">
                          <div className="font-bold text-gray-900">{sub.name || sub.clinic_name}</div>
                          <div className="text-xs text-gray-500 font-mono">{sub.submitter_email || "anonymous"}</div>
                        </td>
                        <td className="px-6 py-5 text-sm text-gray-600">
                          {sub.city}, {sub.province}
                        </td>
                        <td className="px-6 py-5">
                          <a href={sub.source_url} target="_blank" rel="noreferrer" className="text-xs font-semibold text-blue-600 hover:text-blue-800 underline decoration-blue-200 underline-offset-4">View Source</a>
                        </td>
                        <td className="px-6 py-5 text-right space-x-2">
                          <button className="bg-blue-600 hover:bg-blue-700 text-white text-xs font-bold px-4 py-2 rounded-xl transition shadow-sm">Approve</button>
                          <button className="bg-white border border-gray-200 text-gray-400 hover:text-red-500 hover:border-red-100 text-xs font-bold px-4 py-2 rounded-xl transition">Reject</button>
                        </td>
                      </tr>
                    ))
                  )}
                </tbody>
              </table>
            </div>
          )}
        </div>
      </main>
    </div>
  );
}
