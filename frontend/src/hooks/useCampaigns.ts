import { useQuery } from "@tanstack/react-query";
import { getCampaigns } from "../api/client";

export const useCampaigns = (params: Record<string, string | number | undefined>) =>
  useQuery({
    queryKey: ["campaigns", params],
    queryFn: () => getCampaigns(params)
  });

