import { useNavigate } from "react-router-dom";
import { Download, Database } from "lucide-react";
import toast from "react-hot-toast";
import FileUpload from "../components/shared/FileUpload";
import { loadSampleData, uploadCampaignCSV } from "../api/client";

const UploadPage = () => {
  const navigate = useNavigate();

  const handleFileSelect = async (file: File) => {
    try {
      const result = await uploadCampaignCSV(file);
      toast.success(`${result.campaigns_added} campaigns added`);
      navigate("/dashboard");
    } catch (error) {
      toast.error((error as Error).message);
    }
  };

  const handleLoadSample = async () => {
    try {
      const result = await loadSampleData();
      toast.success(`${result.campaigns_added} sample campaigns loaded`);
      navigate("/dashboard");
    } catch (error) {
      toast.error((error as Error).message);
    }
  };

  return (
    <div className="mx-auto max-w-4xl">
      <div className="rounded-[32px] border border-white/60 bg-white/80 p-8 shadow-soft sm:p-12">
        <div className="text-center">
          <p className="text-sm font-medium uppercase tracking-[0.2em] text-brand-primary">Email Campaign Optimizer</p>
          <h2 className="mt-3 text-4xl font-semibold text-brand-text">AI-powered optimization for better open rates.</h2>
          <p className="mx-auto mt-4 max-w-2xl text-base leading-7 text-brand-muted">
            Upload historical campaign data, uncover performance patterns, and generate new sends with subject lines,
            body copy, and send-time recommendations grounded in your own results.
          </p>
        </div>
        <div className="mt-10">
          <FileUpload onFileSelect={handleFileSelect} />
        </div>
        <div className="mt-8 rounded-2xl bg-slate-50 p-6 text-sm text-brand-muted">
          Required columns: campaign_name, sent_date, subject_line, recipient_count, open_count, click_count,
          send_hour, send_day_of_week, audience_segment
        </div>
        <div className="mt-8 flex flex-col gap-4 sm:flex-row sm:justify-center">
          <a className="btn-secondary gap-2" download href="/sample_campaigns.csv">
            <Download size={16} />
            Download Sample CSV Template
          </a>
          <a className="btn-secondary gap-2" href={`${process.env.REACT_APP_API_BASE_URL || "http://localhost:8000"}/health`}>
            <Download size={16} />
            Verify API
          </a>
          <button className="btn-primary gap-2" onClick={handleLoadSample} type="button">
            <Database size={16} />
            Load Sample Data (30 campaigns)
          </button>
        </div>
      </div>
    </div>
  );
};

export default UploadPage;
