import { AccuracyResponse, OptimizationHistoryEntry, OptimizationResult, UpdateActualsPayload } from "../types";
import { useMutation, useQuery } from "@tanstack/react-query";
import { generateOptimization, getOptimization, getOptimizationHistory, updateActuals } from "../api/client";

export const useGenerateOptimization = () =>
  useMutation<OptimizationResult, Error, Parameters<typeof generateOptimization>[0]>({
    mutationFn: generateOptimization
  });

export const useOptimization = (sessionId: string) =>
  useQuery<OptimizationResult, Error>({
    queryKey: ["optimization", sessionId],
    queryFn: () => getOptimization(sessionId),
    enabled: Boolean(sessionId)
  });

export const useOptimizationHistory = () =>
  useQuery<{ optimizations: OptimizationHistoryEntry[]; total: number }, Error>({
    queryKey: ["optimization-history"],
    queryFn: getOptimizationHistory
  });

export const useUpdateActuals = () =>
  useMutation<AccuracyResponse, Error, UpdateActualsPayload>({
    mutationFn: updateActuals
  });
