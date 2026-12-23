import React, { useState, useEffect } from "react";
import { useNavigate } from "react-router-dom";
import axios from "axios";
import {
  FileText,
  Download,
  Calendar,
  ChevronLeft,
  ChevronRight,
  Search,
  X,
  Loader2,
  Eye,
  Home,
} from "lucide-react";
import Navbar from "../components/Navbar";
import Footer from "../components/Footer";

interface Report {
  filename: string;
  size: number;
  created: string;
  date: string;
  task_id: string;
}

const History: React.FC = () => {
  const navigate = useNavigate();
  const [reports, setReports] = useState<Report[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [searchTerm, setSearchTerm] = useState("");
  const [currentPage, setCurrentPage] = useState(1);
  const itemsPerPage = 10;
  const [sortBy, setSortBy] = useState<"newest" | "oldest">("newest");

  useEffect(() => {
    fetchReports();
  }, []);

  const fetchReports = async () => {
    setLoading(true);
    setError(null);

    try {
      const response = await axios.get(
        "http://localhost:8000/api/reports/list",
      );

      if (response.data.success) {
        setReports(response.data.reports || []);
      } else {
        setError(response.data.error || "Failed to load reports");
      }
    } catch (err) {
      setError(
        "Error connecting to server. Please make sure backend is running.",
      );
      console.error("History error:", err);
    } finally {
      setLoading(false);
    }
  };

  const downloadReport = async (filename: string) => {
    try {
      const response = await axios.get(
        `http://localhost:8000/api/reports/${filename}`,
        { responseType: "blob" },
      );

      const url = window.URL.createObjectURL(new Blob([response.data]));
      const link = document.createElement("a");
      link.href = url;
      link.setAttribute("download", filename);
      document.body.appendChild(link);
      link.click();
      link.remove();
      window.URL.revokeObjectURL(url);
    } catch (err) {
      alert("Failed to download report");
      console.error("Download error:", err);
    }
  };

  const formatFileSize = (bytes: number) => {
    if (bytes < 1024) return `${bytes} B`;
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
  };

  const filteredReports = reports
    .filter(
      (report) =>
        report.filename.toLowerCase().includes(searchTerm.toLowerCase()) ||
        report.task_id.toLowerCase().includes(searchTerm.toLowerCase()),
    )
    .sort((a, b) => {
      if (sortBy === "newest") {
        return new Date(b.created).getTime() - new Date(a.created).getTime();
      }
      return new Date(a.created).getTime() - new Date(b.created).getTime();
    });

  const indexOfLastItem = currentPage * itemsPerPage;
  const indexOfFirstItem = indexOfLastItem - itemsPerPage;
  const currentItems = filteredReports.slice(indexOfFirstItem, indexOfLastItem);
  const totalPages = Math.ceil(filteredReports.length / itemsPerPage);

  const paginate = (pageNumber: number) => setCurrentPage(pageNumber);

  const handleSearchChange = (e: React.ChangeEvent<HTMLInputElement>) => {
    setSearchTerm(e.target.value);
    setCurrentPage(1);
  };

  const clearSearch = () => {
    setSearchTerm("");
    setCurrentPage(1);
  };

  if (loading) {
    return (
      <div className="min-h-screen bg-gray-900">
        <Navbar />
        <div className="flex items-center justify-center min-h-[80vh]">
          <div className="text-center">
            <Loader2 className="w-16 h-16 animate-spin text-blue-500 mx-auto mb-4" />
            <p className="text-gray-300 text-lg">Loading reports...</p>
          </div>
        </div>
        <Footer />
      </div>
    );
  }

  return (
    <div className="min-h-screen bg-black text-gray-100">
      <Navbar />

      <div className="container mx-auto px-4 py-8 pt-24">
        <div className="flex flex-col sm:flex-row justify-between items-start sm:items-center gap-4 mb-8">
          <div>
            <h1 className="text-3xl font-bold text-white flex items-center gap-2">
              <FileText className="w-8 h-8 text-blue-500" />
              Detection History
            </h1>
            <p className="text-gray-400 mt-1">
              Total Reports: {filteredReports.length}
            </p>
          </div>

          <button
            onClick={() => navigate("/")}
            className="flex items-center gap-2 px-4 py-2 bg-green-600 text-white rounded-lg hover:bg-green-700 transition shadow-md hover:shadow-lg"
          >
            <Home className="w-4 h-4" />
            Back to Home
          </button>
        </div>

        {error ? (
          <div className="bg-red-900/30 border border-red-800 rounded-xl p-12 text-center shadow-md">
            <div className="text-red-500 text-6xl mb-4">⚠️</div>
            <p className="text-red-400 text-lg mb-4">{error}</p>
            <button
              onClick={fetchReports}
              className="px-6 py-3 bg-red-600 text-white rounded-lg hover:bg-red-700 transition shadow-md hover:shadow-lg"
            >
              Retry
            </button>
          </div>
        ) : (
          <>
            <div className="bg-gray-800 rounded-xl shadow-md p-4 mb-6 border border-gray-700">
              <div className="flex flex-col md:flex-row gap-4">
                <div className="flex-1 relative">
                  <Search className="absolute left-3 top-1/2 transform -translate-y-1/2 text-gray-400 w-5 h-5" />
                  <input
                    type="text"
                    placeholder="Search by filename or task ID..."
                    value={searchTerm}
                    onChange={handleSearchChange}
                    className="w-full pl-10 pr-10 py-3 bg-gray-700 border border-gray-600 rounded-lg focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 outline-none text-white placeholder-gray-400"
                  />
                  {searchTerm && (
                    <button
                      onClick={clearSearch}
                      className="absolute right-3 top-1/2 transform -translate-y-1/2 text-gray-400 hover:text-gray-300"
                    >
                      <X className="w-5 h-5" />
                    </button>
                  )}
                </div>

                <div className="flex gap-2">
                  <select
                    value={sortBy}
                    onChange={(e) =>
                      setSortBy(e.target.value as "newest" | "oldest")
                    }
                    className="px-4 py-3 bg-gray-700 border border-gray-600 rounded-lg text-white focus:ring-2 focus:ring-blue-500/50 focus:border-blue-500 outline-none"
                  >
                    <option value="newest">Newest First</option>
                    <option value="oldest">Oldest First</option>
                  </select>
                </div>
              </div>
            </div>

            {filteredReports.length === 0 ? (
              <div className="bg-gray-800 rounded-xl shadow-md p-16 text-center border border-gray-700">
                <FileText className="w-20 h-20 text-gray-600 mx-auto mb-4" />
                <h3 className="text-2xl font-semibold text-white mb-2">
                  No Reports Found
                </h3>
                <p className="text-gray-400 text-lg">
                  {searchTerm
                    ? "Try a different search term"
                    : "Generate and download a report first."}
                </p>
              </div>
            ) : (
              <>
                <div className="bg-gray-800 rounded-xl shadow-md overflow-hidden border border-gray-700">
                  <div className="overflow-x-auto">
                    <table className="w-full">
                      <thead className="bg-gray-900">
                        <tr>
                          <th className="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                            Report
                          </th>
                          <th className="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                            Task ID
                          </th>
                          <th className="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                            Date & Time
                          </th>
                          <th className="px-6 py-4 text-left text-xs font-medium text-gray-400 uppercase tracking-wider">
                            Size
                          </th>
                          <th className="px-6 py-4 text-right text-xs font-medium text-gray-400 uppercase tracking-wider">
                            Actions
                          </th>
                        </tr>
                      </thead>
                      <tbody className="divide-y divide-gray-700">
                        {currentItems.map((report) => (
                          <tr
                            key={report.filename}
                            className="hover:bg-gray-700 transition"
                          >
                            <td className="px-6 py-4">
                              <div className="flex items-center">
                                <FileText className="w-5 h-5 text-blue-500 mr-3 flex-shrink-0" />
                                <span className="text-sm font-medium text-gray-200 truncate max-w-xs">
                                  {report.filename}
                                </span>
                              </div>
                            </td>
                            <td className="px-6 py-4">
                              <code className="text-xs bg-gray-900 px-2 py-1 rounded font-mono text-gray-300">
                                {report.task_id}
                              </code>
                            </td>
                            <td className="px-6 py-4">
                              <div className="flex items-center text-sm text-gray-300">
                                <Calendar className="w-4 h-4 mr-2 text-gray-500" />
                                {report.date}
                              </div>
                            </td>
                            <td className="px-6 py-4 text-sm text-gray-300">
                              {formatFileSize(report.size)}
                            </td>
                            <td className="px-6 py-4 text-right">
                              <button
                                onClick={() => downloadReport(report.filename)}
                                className="inline-flex items-center px-3 py-2 bg-blue-600/20 text-blue-400 rounded-lg hover:bg-blue-600/30 transition mr-2"
                                title="Download"
                              >
                                <Download className="w-4 h-4" />
                              </button>
                              <button
                                onClick={() =>
                                  window.open(
                                    `http://localhost:8000/api/reports/${report.filename}`,
                                    "_blank",
                                  )
                                }
                                className="inline-flex items-center px-3 py-2 bg-gray-700 text-gray-300 rounded-lg hover:bg-gray-600 transition"
                                title="View"
                              >
                                <Eye className="w-4 h-4" />
                              </button>
                            </td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                </div>

                {totalPages > 1 && (
                  <div className="flex justify-center items-center gap-2 mt-6">
                    <button
                      onClick={() => paginate(currentPage - 1)}
                      disabled={currentPage === 1}
                      className="p-2 rounded-lg border border-gray-700 hover:bg-gray-800 disabled:opacity-50 disabled:cursor-not-allowed transition text-gray-300"
                    >
                      <ChevronLeft className="w-5 h-5" />
                    </button>

                    {[...Array(totalPages)].map((_, i) => (
                      <button
                        key={i + 1}
                        onClick={() => paginate(i + 1)}
                        className={`w-10 h-10 rounded-lg transition ${
                          currentPage === i + 1
                            ? "bg-blue-600 text-white shadow-md"
                            : "border border-gray-700 hover:bg-gray-800 text-gray-300"
                        }`}
                      >
                        {i + 1}
                      </button>
                    ))}

                    <button
                      onClick={() => paginate(currentPage + 1)}
                      disabled={currentPage === totalPages}
                      className="p-2 rounded-lg border border-gray-700 hover:bg-gray-800 disabled:opacity-50 disabled:cursor-not-allowed transition text-gray-300"
                    >
                      <ChevronRight className="w-5 h-5" />
                    </button>
                  </div>
                )}
              </>
            )}
          </>
        )}
      </div>

      <Footer />
    </div>
  );
};

export default History;
