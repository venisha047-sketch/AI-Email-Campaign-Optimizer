import { FormEvent, useState } from "react";
import { useNavigate } from "react-router-dom";
import toast from "react-hot-toast";
import { useGenerateOptimization } from "../../hooks/useOptimize";
import { CampaignType, OptimizeFormData, Segment, Tone } from "../../types";
import { validateOptimizeForm } from "../../utils/validators";

const defaultState: OptimizeFormData = {
  campaign_name: "",
  target_segment: "Premium",
  campaign_type: "Promotional",
  campaign_goal: "",
  key_offer: "",
  tone: "Casual",
  recipient_count: 15000
};

const segments: Segment[] = ["Premium", "Standard", "Free", "All Segments"];
const campaignTypes: CampaignType[] = ["Promotional", "Newsletter", "Product Update", "Re-engagement", "Sales"];
const tones: Tone[] = ["Casual", "Professional", "Urgent", "Storytelling"];

const OptimizeForm = () => {
  const [formData, setFormData] = useState<OptimizeFormData>(defaultState);
  const [errors, setErrors] = useState<Partial<Record<keyof OptimizeFormData, string>>>({});
  const navigate = useNavigate();
  const mutation = useGenerateOptimization();

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    const nextErrors = validateOptimizeForm(formData);
    setErrors(nextErrors);
    if (Object.keys(nextErrors).length > 0) {
      return;
    }
    try {
      const result = await mutation.mutateAsync(formData);
      toast.success("Optimization generated");
      navigate(`/results/${result.session_id}`);
    } catch (error) {
      toast.error((error as Error).message);
    }
  };

  return (
    <form className="card-surface mx-auto max-w-3xl space-y-6 p-8" onSubmit={handleSubmit}>
      <div>
        <p className="text-sm font-medium uppercase tracking-[0.2em] text-brand-primary">Generate Campaign Optimization</p>
        <h2 className="mt-2 text-3xl font-semibold text-brand-text">Turn historical performance into a stronger send.</h2>
      </div>

      <div className="grid gap-6 sm:grid-cols-2">
        <label className="block sm:col-span-2">
          <span className="mb-2 block text-sm font-medium text-brand-text">Campaign Name</span>
          <input className="input-base" value={formData.campaign_name} onChange={(e) => setFormData({ ...formData, campaign_name: e.target.value })} />
          {errors.campaign_name ? <span className="mt-2 block text-sm text-red-600">{errors.campaign_name}</span> : null}
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-brand-text">Audience Segment</span>
          <select className="input-base" value={formData.target_segment} onChange={(e) => setFormData({ ...formData, target_segment: e.target.value as Segment })}>
            {segments.map((segment) => (
              <option key={segment} value={segment}>
                {segment}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-brand-text">Campaign Type</span>
          <select className="input-base" value={formData.campaign_type} onChange={(e) => setFormData({ ...formData, campaign_type: e.target.value as CampaignType })}>
            {campaignTypes.map((type) => (
              <option key={type} value={type}>
                {type}
              </option>
            ))}
          </select>
        </label>

        <label className="block sm:col-span-2">
          <span className="mb-2 block text-sm font-medium text-brand-text">Campaign Goal</span>
          <textarea className="input-base min-h-[120px]" value={formData.campaign_goal} onChange={(e) => setFormData({ ...formData, campaign_goal: e.target.value })} />
          {errors.campaign_goal ? <span className="mt-2 block text-sm text-red-600">{errors.campaign_goal}</span> : null}
        </label>

        <label className="block sm:col-span-2">
          <span className="mb-2 block text-sm font-medium text-brand-text">Key Offer / Message</span>
          <textarea className="input-base min-h-[100px]" value={formData.key_offer} onChange={(e) => setFormData({ ...formData, key_offer: e.target.value })} />
          {errors.key_offer ? <span className="mt-2 block text-sm text-red-600">{errors.key_offer}</span> : null}
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-brand-text">Desired Tone</span>
          <select className="input-base" value={formData.tone} onChange={(e) => setFormData({ ...formData, tone: e.target.value as Tone })}>
            {tones.map((tone) => (
              <option key={tone} value={tone}>
                {tone}
              </option>
            ))}
          </select>
        </label>

        <label className="block">
          <span className="mb-2 block text-sm font-medium text-brand-text">Expected Recipients</span>
          <input className="input-base" min={1} type="number" value={formData.recipient_count} onChange={(e) => setFormData({ ...formData, recipient_count: Number(e.target.value) })} />
          {errors.recipient_count ? <span className="mt-2 block text-sm text-red-600">{errors.recipient_count}</span> : null}
        </label>
      </div>

      <div className="flex flex-col gap-3 sm:flex-row sm:items-center sm:justify-between">
        <p className="text-sm text-brand-muted">
          {mutation.isPending ? "Gemini is analyzing your historical data..." : "Estimated generation time: ~15 seconds"}
        </p>
        <button className="btn-primary" disabled={mutation.isPending} type="submit">
          {mutation.isPending ? "Generating..." : "Generate Optimization"}
        </button>
      </div>
    </form>
  );
};

export default OptimizeForm;

