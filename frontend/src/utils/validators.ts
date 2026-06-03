import { OptimizeFormData } from "../types";

export const validateOptimizeForm = (data: OptimizeFormData): Partial<Record<keyof OptimizeFormData, string>> => {
  const errors: Partial<Record<keyof OptimizeFormData, string>> = {};
  if (!data.campaign_name.trim()) {
    errors.campaign_name = "Campaign name is required.";
  }
  if (data.campaign_goal.trim().length < 10) {
    errors.campaign_goal = "Campaign goal should be at least 10 characters.";
  }
  if (data.key_offer.trim().length < 5) {
    errors.key_offer = "Key offer should be at least 5 characters.";
  }
  if (!data.recipient_count || data.recipient_count < 1) {
    errors.recipient_count = "Recipient count must be at least 1.";
  }
  return errors;
};

