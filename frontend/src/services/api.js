// Sample data for now. Phase 3 replaces this with calls to the backend.
import sample from "./sampleData.json";

export const CLASSES = sample.classes;

export async function getFlows() {
  return sample.flows;
}
