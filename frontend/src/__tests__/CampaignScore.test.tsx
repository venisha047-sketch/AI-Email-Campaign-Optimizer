import { render, screen } from "@testing-library/react";
import CampaignScore from "../components/optimize/CampaignScore";

test("renders predicted metrics summary", () => {
  render(
    <CampaignScore
      metrics={{
        predicted_open_rate: 31.4,
        predicted_ctr: 6.4,
        predicted_opens: 4710,
        predicted_clicks: 960,
        baseline_open_rate: 22,
        baseline_ctr: 4.4,
        lift_open_rate: "+9.4%",
        lift_ctr: "+2.0%",
        segment_avg_open_rate: 28.3
      }}
    />
  );

  expect(screen.getByText(/Predicted Open Rate/i)).toBeInTheDocument();
  expect(screen.getByText(/31.4%/i)).toBeInTheDocument();
});
